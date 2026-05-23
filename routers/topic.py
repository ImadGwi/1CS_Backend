from fastapi import APIRouter, Depends , status , Query 

from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db

from typing import List

from models.Users import User , UserRole
from models.Paginate import PaginationResult
from auth.auth import RoleChecker

from schemas.topic import TopicCreate , TopicUpdate , GetTopic , TopicResponse , DecisionTopic , TopicTagAdd , TopicTagUpdate , TopicTagResponse , GetTopicsByTags , GetTopicsByOwner
from schemas.management import ManagementCreate ,  ManagementResponse , ManagementResponseFullJoin , ManagementResponseFullJoinWithUnassigned, AssignOtherManagers
from services import topic
from services import group

from error.exceptions import BadRequestException



router  = APIRouter(
    prefix="/topic",
    tags=["topic"]
)

allow_create = RoleChecker([UserRole.TEACHER , UserRole.COMPANY])
allow_read = RoleChecker([UserRole.STUDENT , UserRole.TEACHER , UserRole.ADMIN])
allow_delete = RoleChecker([UserRole.ADMIN , UserRole.TEACHER , UserRole.COMPANY])
allow_decision = RoleChecker([UserRole.ADMIN ])

@router.post("",
    status_code=status.HTTP_201_CREATED,
    response_model=TopicResponse,
    description="Create a topic only admin or comapany can do do this "
    )
async def create_topic_router(
    body: TopicCreate,
    current_user = Depends(allow_create),
    db: AsyncSession = Depends(get_db),
    ):
    return await topic.createTopicService(body , current_user , db)
    
@router.get("/me",
    status_code=status.HTTP_200_OK,
    response_model=List[GetTopicsByOwner],
    description="""
    Get all topics created by the current user
    """
    )
async def get_owner_topics_router(
    current_user = Depends(allow_create),
    db: AsyncSession = Depends(get_db),
    ):
    return await topic.getTopicsByOwnerService(current_user , db)


@router.get("/{topicId}",
    status_code=status.HTTP_200_OK,
    response_model=TopicResponse,
    description="Get a topic by id "
    )
async def get_topic_router(
    topicId: int,
    current_user = Depends(allow_read),
    db: AsyncSession = Depends(get_db),
    ):
    return await topic.getTopicByIdService(topicId , db)

@router.post("/all-by-status",
    status_code=status.HTTP_200_OK,
    response_model=PaginationResult[TopicResponse],
    description="""
    Get all topics in body send a 
    status if you want get all status send empty body {}\n
    you can send createdBy if you want get all topics by the topic owner (how create the topic)
    """
    )
async def get_topics_router(
    body: GetTopic,
    page: int = Query(default=1 , ge=1),
    page_size: int = Query(default=10 , ge=1),
    current_user = Depends(allow_read),
    db: AsyncSession = Depends(get_db),
    ):
    return await topic.getTopicsService(body , page , page_size , db)

@router.post("/tag",
    status_code=status.HTTP_200_OK,
    response_model=PaginationResult[TopicResponse],
    description="Get Topic by tags"
    )
async def get_topics_by_tags_router(
    body: GetTopicsByTags,
    page: int = Query(default=1 , ge=1),
    page_size: int = Query(default=10 , ge=1),
    current_user = Depends(allow_read),
    db: AsyncSession = Depends(get_db),
    ):
    return await topic.getTopicsByTagsService(body , page , page_size , db)

@router.post("/add-tag/{topicId}",
    status_code=status.HTTP_200_OK,
    response_model=TopicResponse,
    description="Add a tags for a topic"
    )
async def add_tag_router(
    topicId: int,
    body: List[TopicTagAdd],
    current_user = Depends(allow_create),
    db: AsyncSession = Depends(get_db),
    ):
    return await topic.addTagService(topicId , body , current_user , db)



@router.patch("/update-tag/{tagId}",
    status_code=status.HTTP_200_OK,
    response_model=TopicTagResponse,
    description="Update a tags for a topic"
    )
async def update_tag_router(
    tagId: int,
    body: TopicTagUpdate,
    current_user = Depends(allow_create),
    db: AsyncSession = Depends(get_db),
    ):
    return await topic.updateTagService(tagId , body , db , current_user)



@router.patch("/assign-managers",
    status_code=status.HTTP_200_OK,
    response_model=ManagementResponse,
    description="Assign a list of secondary managers (teachers) to an existing management record"
    )
async def assign_managers_router(
    body: AssignOtherManagers,
    current_user = Depends(allow_decision),
    db: AsyncSession = Depends(get_db),
    ):
    
    return await topic.assignOtherManagersService(body, current_user, db)


@router.patch("/{topicId}",
    status_code=status.HTTP_200_OK,
    response_model=TopicResponse,
    description="Update a topic"
    )
async def update_topic_router(
    topicId: int,
    body: TopicUpdate,
    current_user = Depends(allow_create),
    db: AsyncSession = Depends(get_db),
    ):
    if topicId != body.id:
        raise BadRequestException("Topic id does not match")
    return await topic.updateTopicService(body , current_user , db)



@router.delete("/{topicId}",
    status_code=status.HTTP_204_NO_CONTENT,
    description="Delete a topic"
    )
async def delete_topic_router(
    topicId: int,
    current_user = Depends(allow_delete),
    db: AsyncSession = Depends(get_db),
    ):
    return await topic.deleteTopicService(topicId , current_user , db)

@router.post("/decision",
    status_code=status.HTTP_200_OK,
    response_model=TopicResponse,
    description="""
    Approve or reject a topic only admin can do this \n
    when you reject a topic you should send a reason\n
    """
    )
async def decision_topic_router(
    body: DecisionTopic,
    current_user = Depends(allow_decision),
    db: AsyncSession = Depends(get_db),
    ):
    return await topic.decisionTopicService(body , current_user=current_user , db=db)


@router.post("/attach" ,
    status_code=status.HTTP_200_OK,
    response_model=ManagementResponse,
    description="attach a topic to group"
    )
async def attach_topic_to_group(
    body:ManagementCreate,
    current_user = Depends(allow_decision),
    db : AsyncSession = Depends(get_db),
    ):

    return await topic.attachTopicService(body , db)



@router.post("/random-attach" ,
    status_code=status.HTTP_200_OK,
    response_model=List[ManagementResponseFullJoin],
    description="attach a topic to group randomly"
    )
async def random_attach_router(
    # current_user = Depends(allow_decision),
    db : AsyncSession = Depends(get_db),
    ):
    await group.auto_create_monome_groups_for_ungrouped_students(db)
    return await topic.randomAttachService( db)




@router.post("/top-avg-attach" ,
    status_code=status.HTTP_200_OK,
    response_model=ManagementResponseFullJoinWithUnassigned,
    description="attach a topic to group randomly"
    )
async def top_avg_attach_router(
    # current_user = Depends(allow_decision),
    includeAll: bool = Query(default=False),
    db : AsyncSession = Depends(get_db),
    ):
    await group.auto_create_monome_groups_for_ungrouped_students(db)

    return await topic.topAvgAttachService(db , includeAll)


