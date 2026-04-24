import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from models.Users import Teacher, Student
from models.Group import Group
from models.Document import Document, DocumentType
from models.Management import Management
from db.database import Base
from schemas.docuemnt import DocumentByType
from services.document import getDocumentByTypeService
from error.exceptions import NotFoundException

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


@pytest_asyncio.fixture
async def seed(db: AsyncSession):
    """
    Seeds:
      - 2 teachers, 3 students
      - 2 groups (group1: student1+student2, group2: student3)
      - teacher1 manages group1, teacher2 manages group2
      - 4 documents across groups and types
    """
    teacher1 = Teacher(email="t1@test.com", password="p", fullName="Teacher 1", role="teacher", isActive=True)
    teacher2 = Teacher(email="t2@test.com", password="p", fullName="Teacher 2", role="teacher", isActive=True)

    student1 = Student(email="s1@test.com", password="p", fullName="Student 1", role="student", isActive=True, studentId="stu1")
    student2 = Student(email="s2@test.com", password="p", fullName="Student 2", role="student", isActive=True, studentId="stu2")
    student3 = Student(email="s3@test.com", password="p", fullName="Student 3", role="student", isActive=True, studentId="stu3")

    db.add_all([teacher1, teacher2, student1, student2, student3])
    await db.flush()

    group1 = Group(title="Group 1", leaderId=student1.id)
    group2 = Group(title="Group 2", leaderId=student3.id)
    db.add_all([group1, group2])
    await db.flush()

    student1.groupId = group1.id
    student2.groupId = group1.id
    student3.groupId = group2.id

    from models.Topic import Topic, TopicStatus
    topic1 = Topic(title="T1", description="d", status=TopicStatus.APPROVED,
                   maxGroupNumber=2, actualGroupNumber=0, createdBy=teacher1.id)
    topic2 = Topic(title="T2", description="d", status=TopicStatus.APPROVED,
                   maxGroupNumber=2, actualGroupNumber=0, createdBy=teacher2.id)
    db.add_all([topic1, topic2])
    await db.flush()

    from datetime import datetime
    now = datetime.utcnow()
    mgt1 = Management(groupId=group1.id, topicId=topic1.id, managerId=teacher1.id, updatedAt=now)
    mgt2 = Management(groupId=group2.id, topicId=topic2.id, managerId=teacher2.id, updatedAt=now)
    db.add_all([mgt1, mgt2])
    await db.flush()

    doc1 = Document(title="Advance G1", docType=DocumentType.ADVANCE,
                    url="http://x/1", extension="pdf", senderId=student1.id, groupId=group1.id)
    doc2 = Document(title="Final G1", docType=DocumentType.FINAL_REPORT,
                    url="http://x/2", extension="pdf", senderId=student1.id, groupId=group1.id)
    doc3 = Document(title="Advance G2", docType=DocumentType.ADVANCE,
                    url="http://x/3", extension="pdf", senderId=student3.id, groupId=group2.id)
    doc4 = Document(title="Livrable G2", docType=DocumentType.LIVRABLE,
                    url="http://x/4", extension="pdf", senderId=student3.id, groupId=group2.id)
    db.add_all([doc1, doc2, doc3, doc4])
    await db.commit()

    return {
        "teacher1": teacher1, "teacher2": teacher2,
        "student1": student1, "student2": student2, "student3": student3,
        "group1": group1, "group2": group2,
        "docs": [doc1, doc2, doc3, doc4],
    }


# ---------------------------------------------------------------------------
# Teacher — happy path
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_teacher_gets_docs_filtered_by_type(db, seed):
    body = DocumentByType(docType=DocumentType.ADVANCE)
    result = await getDocumentByTypeService(body, seed["teacher1"], db)

    assert len(result) == 1
    assert result[0].title == "Advance G1"


@pytest.mark.asyncio
async def test_teacher2_sees_only_own_groups(db, seed):
    body = DocumentByType(docType=DocumentType.ADVANCE)
    result = await getDocumentByTypeService(body, seed["teacher2"], db)

    assert len(result) == 1
    assert result[0].title == "Advance G2"


@pytest.mark.asyncio
async def test_teacher_empty_result_for_unused_type(db, seed):
    body = DocumentByType(docType=DocumentType.DEFENSE_SLIDE)
    result = await getDocumentByTypeService(body, seed["teacher1"], db)

    assert result == []


# ---------------------------------------------------------------------------
# Teacher — error cases
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_teacher_with_no_managed_groups_raises_404(db):
    lonely_teacher = Teacher(email="lonely@t.com", password="p", fullName="Lonely", role="teacher", isActive=True)
    db.add(lonely_teacher)
    await db.commit()

    body = DocumentByType(docType=DocumentType.ADVANCE)
    with pytest.raises(NotFoundException):
        await getDocumentByTypeService(body, lonely_teacher, db)


# ---------------------------------------------------------------------------
# Student — happy path
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_student_sees_own_group_docs(db, seed):
    body = DocumentByType(docType=DocumentType.ADVANCE)
    result = await getDocumentByTypeService(body, seed["student1"], db)

    assert len(result) == 1
    assert result[0].groupId == seed["group1"].id


@pytest.mark.asyncio
async def test_student_does_not_see_other_group_docs(db, seed):
    body = DocumentByType(docType=DocumentType.LIVRABLE)
    result = await getDocumentByTypeService(body, seed["student1"], db)

    assert result == []


# ---------------------------------------------------------------------------
# Student — error cases
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_student_without_group_raises_404(db):
    solo = Student(email="solo@s.com", password="p", fullName="Solo", role="student",
                   isActive=True, studentId="solo1", groupId=None)
    db.add(solo)
    await db.commit()

    body = DocumentByType(docType=DocumentType.ADVANCE)
    with pytest.raises(NotFoundException):
        await getDocumentByTypeService(body, solo, db)
