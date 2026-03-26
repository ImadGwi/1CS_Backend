import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select

from models.Users import Teacher, Student
from models.Group import Group
from models.Topic import Topic, TopicStatus
from models.Management import Management
from db.database import Base
from services.topic import randomAttachService

# Setup in-memory sqlite engine
engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

@pytest_asyncio.fixture(scope="function")
async def db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    session = AsyncSessionLocal()
    yield session
    
    await session.close()
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_random_attach_service(db: AsyncSession):
    # 1. Setup Data - Users
    teacher1 = Teacher(email="t1@test.com", password="pass", fullName="Teacher 1", role="teacher", isActive=True)
    teacher2 = Teacher(email="t2@test.com", password="pass", fullName="Teacher 2", role="teacher", isActive=True)
    
    student1 = Student(email="s1@test.com", password="pass", fullName="Student 1", role="student", isActive=True, studentId="stu1")
    student2 = Student(email="s2@test.com", password="pass", fullName="Student 2", role="student", isActive=True, studentId="stu2")
    student3 = Student(email="s3@test.com", password="pass", fullName="Student 3", role="student", isActive=True, studentId="stu3")
    
    db.add_all([teacher1, teacher2, student1, student2, student3])
    await db.flush()

    # 2. Add Groups
    group1 = Group(title="Group 1", leaderId=student1.id)
    group2 = Group(title="Group 2", leaderId=student2.id)
    group3 = Group(title="Group 3", leaderId=student3.id)
    
    db.add_all([group1, group2, group3])
    await db.flush()
    
    # 3. Add Topics
    # Topic 1: APPROVED, Unreserved -> Free to be attached
    topic1 = Topic(title="Topic 1", description="desc", status=TopicStatus.APPROVED, reservedGroup=None, 
                   maxGroupNumber=1, actualGroupNumber=0, createdBy=teacher1.id)
                   
    # Topic 2: APPROVED, Reserved to Group1 -> Should not be used in random attach
    topic2 = Topic(title="Topic 2", description="desc", status=TopicStatus.APPROVED, reservedGroup=group1.id, 
                   maxGroupNumber=1, actualGroupNumber=0, createdBy=teacher2.id)
                   
    # Topic 3: PENDING, Unreserved -> Not APPROVED, should be ignored
    topic3 = Topic(title="Topic 3", description="desc", status=TopicStatus.PENDING, reservedGroup=None, 
                   maxGroupNumber=1, actualGroupNumber=0, createdBy=teacher2.id)
                   
    # Topic 4: APPROVED, Unreserved -> Free to be attached, max capacity 2
    topic4 = Topic(title="Topic 4", description="desc", status=TopicStatus.APPROVED, reservedGroup=None, 
                   maxGroupNumber=2, actualGroupNumber=0, createdBy=teacher1.id)
                   
    db.add_all([topic1, topic2, topic3, topic4])
    await db.flush()
    
    # 4. Group 1 already has a topic assigned (Topic 2 reserved for it)
    # Give group1 an existing management
    mgt1 = Management(groupId=group1.id, topicId=topic2.id, managerId=teacher2.id)
    topic2.actualGroupNumber = 1
    db.add(mgt1)
    await db.commit()
    
    # --- Execute Subject under test ---
    # We have 3 groups total. Group 1 is already assigned -> shouldn't be picked.
    # Group 2 and Group 3 are unassigned.
    # Topic 1 (max=1) and Topic 4 (max=2) are free topics
    # Result should be: Group 2 and Group 3 both receive a topic.
    
    res = await randomAttachService(db)
    
    # Validate the results
    result = await db.execute(select(Management))
    all_managements = result.scalars().all()
    
    # Total managements should be 3 (1 existing + 2 newly added)
    assert len(all_managements) == 3
    
    # Groups 1, 2, and 3 should all be assigned to exactly 1 topic
    assigned_groups = {m.groupId for m in all_managements}
    assert assigned_groups == {group1.id, group2.id, group3.id}
    
    # Group 1 should still be on Topic 2
    group1_mgt = next(m for m in all_managements if m.groupId == group1.id)
    assert group1_mgt.topicId == topic2.id
    
    # Topic 3 should not be in any management
    assert all(m.topicId != topic3.id for m in all_managements)
    
    # Refresh topics from db and check actualGroupNumber increments
    await db.refresh(topic1)
    await db.refresh(topic4)
    total_assigned_free_topics = topic1.actualGroupNumber + topic4.actualGroupNumber
    assert total_assigned_free_topics == 2 # 2 new assignments distributed among Topic 1 and 4

    # --- Print Styled Results ---
    print("\n" + "="*80)
    print(" 🎯 RANDOM ATTACH TEST RESULTS ".center(80, "="))
    print("="*80)
    
    print("\n" + " DATABASE AFTER ATTACH ".center(50, "-"))
    
    # Need to load relationships manually since we're inside a test with simple selects
    from sqlalchemy.orm import selectinload
    res_mgt = await db.execute(
        select(Management)
        .options(selectinload(Management.group), selectinload(Management.topic), selectinload(Management.teacher))
    )
    all_final_mgt = res_mgt.scalars().all()

    for idx, m in enumerate(all_final_mgt, 1):
        topic_title = m.topic.title if m.topic else f"ID:{m.topicId}"
        group_title = m.group.title if m.group else f"ID:{m.groupId}"
        teacher_name = m.teacher.fullName if m.teacher else (f"ID:{m.managerId}" if m.managerId else "None")
        
        print(f" {idx}. Group: {group_title:<10} | Topic: {topic_title:<10} | Supervisor: {teacher_name}")
    
    print("\n" + " TOPICS STATUS (Slots Used) ".center(50, "-"))
    res_topics = await db.execute(select(Topic))
    all_topics = res_topics.scalars().all()
    
    for t in all_topics:
        reserved_for = f"Reserved -> Group {t.reservedGroup}" if t.reservedGroup else "Unreserved"
        print(f" - {t.title:<10}: {t.actualGroupNumber}/{t.maxGroupNumber} slots taken | {t.status.name:<8} | {reserved_for}")

    print("\n" + "="*80 + "\n")
