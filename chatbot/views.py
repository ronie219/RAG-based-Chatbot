"""
API views for the chatbot application.
"""
import logging
import uuid
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from .serializers import ChatRequestSerializer, ChatResponseSerializer
from .services.service_factory import ServiceFactory

logger = logging.getLogger(__name__)


class ChatView(APIView):
    """API view for handling chat requests."""
    
    permission_classes = [AllowAny]
    
    def post(self, request):
        """
        Handle POST request for chat.
        
        Expected request body:
        {
            "message": "user's question",
            "conversation_id": "optional conversation id"
        }
        
        Returns:
        {
            "response": "bot's response",
            "conversation_id": "conversation id",
            "sources": [list of source documents]
        }
        """
        try:
            # Validate request data
            serializer = ChatRequestSerializer(data=request.data)
            if not serializer.is_valid():
                logger.warning(f"Invalid request data: {serializer.errors}")
                return Response(
                    {'error': 'Invalid request data', 'details': serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            message = serializer.validated_data['message']
            conversation_id = serializer.validated_data.get('conversation_id') or str(uuid.uuid4())
            
            logger.info(f"Processing chat request: conversation_id={conversation_id}, message_length={len(message)}")
            
            # Get RAG service and process query
            rag_service = ServiceFactory.get_rag_service()
            result = rag_service.query(message, k=4)
            
            # Prepare response
            response_data = {
                'response': result['response'],
                'conversation_id': conversation_id,
                'sources': result.get('sources', [])
            }
            
            response_serializer = ChatResponseSerializer(data=response_data)
            if response_serializer.is_valid():
                logger.info(f"Successfully processed chat request: conversation_id={conversation_id}")
                return Response(response_serializer.validated_data, status=status.HTTP_200_OK)
            else:
                logger.error(f"Error serializing response: {response_serializer.errors}")
                return Response(
                    {'error': 'Error processing response'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
                
        except Exception as e:
            logger.error(f"Error processing chat request: {str(e)}", exc_info=True)
            return Response(
                {
                    'error': 'Internal server error',
                    'message': str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

