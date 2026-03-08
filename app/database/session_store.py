from langchain_community.chat_message_histories import SQLChatMessageHistory

# Step 9: Implement conversation memory
# LangChain provides numerous Memory/History backends. SQLChatMessageHistory uses
# SQLAlchemy to store interactions persistently in a relational database.
# For production at massive scale, this would be swapped to `RedisChatMessageHistory`.

def get_session_history(session_id: str):
    """
    Retrieves or creates a message history object for a given user session.
    """
    
    # We use SQLite for ease of demonstration, but `sqlite:///memory.db` can be replaced
    # with a PostgreSQL connection string (e.g., `postgresql://...`) in production.
    return SQLChatMessageHistory(
        session_id=session_id,
        connection_string="sqlite:///data/memory.db"
    )
