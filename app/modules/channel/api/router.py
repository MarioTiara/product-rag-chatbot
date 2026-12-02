from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.modules.channel.api.dependencies import ChannelActor, get_channel_actor
from app.modules.channel.api.schemas import (
    ChannelConversationResponse,
    ChannelDeliveryRequest,
    ChannelDeliveryResponse,
    ClearChannelConversationResponse,
    DeliveryRecordResponse,
    RecordIncomingChannelMessageRequest,
    ResolveChannelConversationRequest,
)
from app.modules.channel.application.dtos import (
    ClearChannelConversationInput,
    RecordIncomingChannelMessageInput,
    RecordOutboundDeliveryInput,
    ResolveChannelConversationInput,
)
from app.modules.channel.application.exceptions import (
    ChannelConversationAccessDeniedError,
    ConversationUnavailableError,
)
from app.modules.channel.application.services.channel_delivery_service import (
    ChannelDeliveryService,
)
from app.modules.channel.application.services.channel_routing_service import (
    ChannelRoutingService,
)
from app.modules.channel.domain.exceptions import (
    ChannelConversationNotFoundError,
    ChannelDomainError,
    ChannelMessageNotFoundError,
    DuplicateChannelConversationError,
    DuplicateChannelMessageError,
    InvalidDeliveryTransitionError,
)
from app.modules.channel.infrastructure.dependencies import (
    get_channel_delivery_service,
    get_channel_routing_service,
)
from app.shared.domain.enums.channel_type import ChannelType

router = APIRouter(
    prefix="/channel-messages",
    tags=["Channel Messages"],
    dependencies=[Depends(get_channel_actor)],
)

conversations_router = APIRouter(
    prefix="/channel-conversations",
    tags=["Channel Conversations"],
    dependencies=[Depends(get_channel_actor)],
)


def _bad_request(message: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=message,
    )


@router.post(
    "/delivery",
    response_model=ChannelDeliveryResponse,
    status_code=status.HTTP_200_OK,
)
async def record_channel_delivery(
    payload: ChannelDeliveryRequest,
    service: ChannelDeliveryService = Depends(get_channel_delivery_service),
) -> ChannelDeliveryResponse:
    try:
        record = await service.record_outbound_delivery(
            RecordOutboundDeliveryInput(
                internal_message_id=payload.internal_message_id,
                channel_conversation_id=payload.channel_conversation_id,
                channel_message_id=payload.channel_message_id,
                delivery_status=payload.delivery_status,
            )
        )
    except ChannelConversationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except (InvalidDeliveryTransitionError, ChannelDomainError) as exc:
        raise _bad_request(str(exc)) from exc

    return ChannelDeliveryResponse(
        success=True,
        message="Channel message delivery recorded successfully.",
        internal_message_id=record.internal_message_id,
        channel_conversation_id=record.channel_conversation_id,
        channel_message_id=record.channel_message_id,
        channel=payload.channel,
        delivery_status=record.delivery_status.value,
    )


@router.post(
    "/incoming",
    response_model=DeliveryRecordResponse,
    status_code=status.HTTP_201_CREATED,
)
async def record_incoming_channel_message(
    payload: RecordIncomingChannelMessageRequest,
    service: ChannelDeliveryService = Depends(get_channel_delivery_service),
) -> DeliveryRecordResponse:
    try:
        record = await service.record_incoming_message(
            RecordIncomingChannelMessageInput(
                internal_message_id=payload.internal_message_id,
                channel_conversation_id=payload.channel_conversation_id,
                channel_message_id=payload.channel_message_id,
                message_type=payload.message_type,
            )
        )
    except ChannelConversationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except ChannelDomainError as exc:
        raise _bad_request(str(exc)) from exc

    return DeliveryRecordResponse(
        id=record.id,
        internal_message_id=record.internal_message_id,
        channel_conversation_id=record.channel_conversation_id,
        channel_message_id=record.channel_message_id,
        message_type=record.message_type,
        direction=record.direction,
        delivery_status=record.delivery_status,
    )


@router.delete(
    "/clear",
    response_model=ClearChannelConversationResponse,
    status_code=status.HTTP_200_OK,
)
async def clear_channel_conversation(
    channel: ChannelType,
    channel_chat_id: str,
    channel_thread_id: str = "",
    actor: ChannelActor = Depends(get_channel_actor),
    service: ChannelRoutingService = Depends(get_channel_routing_service),
) -> ClearChannelConversationResponse:
    try:
        await service.clear_channel_conversation(
            ClearChannelConversationInput(
                channel=channel,
                channel_chat_id=channel_chat_id,
                channel_thread_id=channel_thread_id,
                actor_user_id=actor.user_id,
            )
        )
    except ChannelConversationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except ChannelConversationAccessDeniedError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc
    except ConversationUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except ChannelDomainError as exc:
        raise _bad_request(str(exc)) from exc

    return ClearChannelConversationResponse(
        success=True,
        message="Conversation deleted successfully.",
        channel=channel.value,
        channel_chat_id=channel_chat_id,
    )


@conversations_router.post(
    "/resolve",
    response_model=ChannelConversationResponse,
    status_code=status.HTTP_200_OK,
)
async def resolve_channel_conversation(
    payload: ResolveChannelConversationRequest,
    service: ChannelRoutingService = Depends(get_channel_routing_service),
) -> ChannelConversationResponse:
    try:
        binding = await service.resolve_channel_conversation(
            ResolveChannelConversationInput(
                channel=payload.channel,
                channel_chat_id=payload.channel_chat_id,
                channel_thread_id=payload.channel_thread_id,
                conversation_title=payload.conversation_title,
            )
        )
    except DuplicateChannelConversationError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except ConversationUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except ChannelDomainError as exc:
        raise _bad_request(str(exc)) from exc

    if binding.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Channel conversation was not persisted.",
        )

    return ChannelConversationResponse(
        id=binding.id,
        conversation_id=binding.conversation_id,
        channel=binding.channel.value,
        channel_chat_id=binding.channel_chat_id,
        channel_thread_id=binding.channel_thread_id,
    )
