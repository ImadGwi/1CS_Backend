import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, selectinload

from db.database import Base
from models.Group import Group
from models.Users import Student
from services.group import auto_create_monome_groups_for_ungrouped_students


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
async def test_auto_create_monome_groups_for_ungrouped_students(db: AsyncSession):
    # Eligible students: active + no group
    student1 = Student(
        email="s1@test.com",
        password="pass",
        fullName="Student 1",
        role="student",
        isActive=True,
        studentId="stu1",
    )
    student2 = Student(
        email="s2@test.com",
        password="pass",
        fullName="Student 2",
        role="student",
        isActive=True,
        studentId="stu2",
    )

    # Not eligible: inactive
    student3 = Student(
        email="s3@test.com",
        password="pass",
        fullName="Student 3",
        role="student",
        isActive=False,
        studentId="stu3",
    )

    # Not eligible: already grouped
    student4 = Student(
        email="s4@test.com",
        password="pass",
        fullName="Student 4",
        role="student",
        isActive=True,
        studentId="stu4",
    )

    db.add_all([student1, student2, student3, student4])
    await db.flush()

    existing_group = Group(title="Existing Group", leaderId=student4.id)
    db.add(existing_group)
    await db.flush()
    student4.groupId = existing_group.id
    await db.commit()

    created_count = await auto_create_monome_groups_for_ungrouped_students(db)
    assert created_count == 2

    students_result = await db.execute(select(Student))
    all_students = students_result.scalars().all()
    students_by_student_id = {s.studentId: s for s in all_students}

    monome_groups_result = await db.execute(
        select(Group)
        .options(selectinload(Group.students))
        .where(Group.title.like("Monome %"))
    )
    monome_groups = monome_groups_result.scalars().all()

    assert len(monome_groups) == 2
    assert {g.leaderId for g in monome_groups} == {student1.id, student2.id}

    for group in monome_groups:
        assert len(group.students) == 1
        assert group.students[0].id == group.leaderId

    assert students_by_student_id["stu1"].groupId is not None
    assert students_by_student_id["stu2"].groupId is not None
    assert students_by_student_id["stu3"].groupId is None
    assert students_by_student_id["stu4"].groupId == existing_group.id

    total_groups_result = await db.execute(select(Group))
    total_groups = total_groups_result.scalars().all()
    assert len(total_groups) == 3

    print("\n" + "=" * 70)
    print(" AUTO CREATE MONOME GROUPS - RESUME ".center(70, "="))
    print("=" * 70)
    print(f"Created groups count: {created_count}")
    print(f"Total groups in DB: {len(total_groups)}")
    print(
        f"Eligible students grouped: stu1 -> {students_by_student_id['stu1'].groupId}, "
        f"stu2 -> {students_by_student_id['stu2'].groupId}"
    )
    print(f"Ineligible inactive student: stu3 -> {students_by_student_id['stu3'].groupId}")
    print(
        f"Ineligible already grouped student: stu4 -> {students_by_student_id['stu4'].groupId}"
    )
    print("=" * 70 + "\n")
