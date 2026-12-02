from __future__ import annotations

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.channel.application.ports.conversation_port import (
    ConversationPort,
)
from app.modules.channel.application.ports.unit_of_work import ChannelUnitOfWork
from app.modules.channel.application.services.channel_delivery_service import (
    ChannelDeliveryService,
)
from app.modules.channel.application.services.channel_routing_service import (
    ChannelRoutingService,
)
from app.modules.channel.contracts.facade import ChannelFacade
from app.modules.channel.infrastructure.adapters.conversation_facade_adapter import (
    ConversationFacadeAdapter,
    ConversationFacadeProtocol,
    UnavailableConversationFacade,
)
from app.modules.channel.infrastructure.persistence.unit_of_work import (
    SqlAlchemyChannelUnitOfWork,
)
from app.shared.database.session import get_session


def get_channel_unit_of_work(
    session: AsyncSession = Depends(get_session),
) -> ChannelUnitOfWork:
    return SqlAlchemyChannelUnitOfWork(session=session)


def get_conversation_facade() -> ConversationFacadeProtocol:
    """Return the Conversation facade used by the Channel context.

    The Conversation bounded context is not implemented yet. Until it is, this
    provider returns a placeholder that raises ``ConversationUnavailableError``
    when a conversation operation is actually requested, keeping Channel
    importable and delivery-only flows usable in isolation.
    """
    try:
        from app.modules.conversation.contracts import ConversationFacade
    except ImportError:
        return UnavailableConversationFacade()

    return ConversationFacade()


def get_conversation_port(
    facade: ConversationFacadeProtocol = Depends(get_conversation_facade),
) -> ConversationPort:
    return ConversationFacadeAdapter(facade)


def get_channel_routing_service(
    uow: ChannelUnitOfWork = Depends(get_channel_unit_of_work),
    conversation_port: ConversationPort = Depends(get_conversation_port),
) -> ChannelRoutingService:
    return ChannelRoutingService(
        uow=uow,
        conversation_port=conversation_port,
    )


def get_channel_delivery_service(
    uow: ChannelUnitOfWork = Depends(get_channel_unit_of_work),
) -> ChannelDeliveryService:
    return ChannelDeliveryService(uow=uow)


def get_channel_facade(
    routing_service: ChannelRoutingService = Depends(
        get_channel_routing_service
    ),
    delivery_service: ChannelDeliveryService = Depends(
        get_channel_delivery_service
    ),
) -> ChannelFacade:
    return ChannelFacade(
        routing_service=routing_service,
        delivery_service=delivery_service,
    )
