# from pymongo import MongoClient

# class MongoDBHandler:
#     def __init__(self, uri="mongodb://localhost:27017", db_name="chat-session", collection_name="session_id"):
#         # Initialize MongoDB connection
#         self.client = MongoClient(uri)
#         self.db = self.client[db_name]
#         self.collection = self.db[collection_name]
    
#     def store_session(self, session_id, session_data):
#         # Insert or update session data in MongoDB
#         # Ensure that session_data is structured properly before storing
#         self.collection.update_one(
#             {"session_id": session_id},
#             {"$set": {"session_data": session_data}},
#             upsert=True  # Insert if the session_id does not exist
#         )
    
#     def retrieve_session(self, session_id):
#         # Retrieve session data from MongoDB
#         session = self.collection.find_one({"session_id": session_id})
#         if session and "session_data" in session:
#             return session["session_data"]
#         return None  # Return None if session or session_data not found
    
#     def delete_session(self, session_id):
#         # Delete session data after conversation ends
#         self.collection.delete_one({"session_id": session_id})

#===========================================================================================================

import uuid  # For generating unique session IDs
from pymongo import MongoClient

# MongoDB handler class based on your provided structure
class MongoDBHandler:
    def __init__(self, uri="mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin", db_name="chat-session"):
        print(f"Initializing MongoDBHandler with URI: {uri} and Database Name: {db_name}")
        self.client = MongoClient(uri)
        self.db = self.client[db_name]
        self.collection = None  # No default collection set
        print("MongoDB connection established successfully")

    def set_collection(self, collection_name):
        # Dynamically set the collection name
        print(f"Setting collection to: {collection_name}")
        self.collection = self.db[collection_name]

    def store_session(self, session_id, session_data):
        # Insert or update session data in MongoDB
        try:
            print(f"Attempting to store session: {session_id} with data: {session_data}")
            # Check if session already exists
            existing_session = self.retrieve_session(session_id)
            if existing_session:
                print(f"Session {session_id} already exists. Updating session data.")
            else:
                print(f"Storing new session {session_id} in collection: {self.collection.name}")

            self.collection.update_one(
                {"session_id": session_id},
                {"$set": {"session_data": session_data}},
                upsert=True  # Insert if the session_id does not exist
            )
            print(f"Successfully stored session {session_id} in collection: {self.collection.name}")
        except Exception as e:
            print(f"Error while storing session in {self.collection.name}: {str(e)}")
            raise e
    
    def retrieve_session(self, session_id):
        # Retrieve session data from MongoDB
        try:
            print(f"Retrieving session: {session_id} from collection: {self.collection.name}")
            session = self.collection.find_one({"session_id": session_id})
            if session and "session_data" in session:
                print(f"Session data for {session_id}: {session['session_data']}")
                return session["session_data"]
            print(f"Session {session_id} not found or missing data")
            return None  # Return None if session or session_data not found
        except Exception as e:
            print(f"Error while retrieving session from {self.collection.name}: {str(e)}")
            raise e
    
    def delete_session(self, session_id):
        # Delete session data after conversation ends
        try:
            print(f"Attempting to delete session: {session_id} from collection: {self.collection.name}")
            self.collection.delete_one({"session_id": session_id})
            print(f"Successfully deleted session {session_id} from collection: {self.collection.name}")
        except Exception as e:
            print(f"Error while deleting session from {self.collection.name}: {str(e)}")
            raise e


# MongoDB handler instance for storing and retrieving session data
print("Creating MongoDBHandler instance")
db_handler = MongoDBHandler(uri="mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin", db_name="chat-session")

# Function to automatically generate session ID
def generate_session_id():
    session_id = str(uuid.uuid4())  # Generate a unique session ID
    print(f"Generated session ID: {session_id}")
    return session_id

# Function to dynamically set the collection and store session data
def store_session_in_db(session_id, task_name, result):
    try:
        # Dynamically update the collection name based on the task
        collection_name = f"{task_name.replace(' ', '-').lower()}"
        print(f"Setting collection to {collection_name} for task: {task_name}")
        db_handler.set_collection(collection_name)  # Set the collection dynamically

        # Check if session with the same ID already exists
        print(f"Checking if session {session_id} exists in collection: {collection_name}")
        existing_session = db_handler.retrieve_session(session_id)
        
        if existing_session:
            print(f"Session {session_id} already exists. Updating session.")
        else:
            print(f"Inserting new session {session_id} into collection: {collection_name}")

        db_handler.store_session(session_id, {"response": result})  # Store the session data
        print(f"Session {session_id} successfully stored/updated with result: {result}")
    except Exception as e:
        print(f"Error while storing session in {collection_name}: {str(e)}")
        raise e

# Function to retrieve session data (if needed)
def retrieve_session_from_db(session_id, task_name):
    try:
        # Dynamically update the collection name based on the task
        collection_name = f"{task_name.replace(' ', '-').lower()}"
        print(f"Setting collection to {collection_name} for task: {task_name}")
        db_handler.set_collection(collection_name)  # Set the collection dynamically

        # Debug print to ensure correct collection and session retrieval
        print(f"Retrieving session {session_id} from collection: {collection_name}")
        session_data = db_handler.retrieve_session(session_id)  # Retrieve the session data

        if session_data:
            print(f"Session {session_id} retrieved successfully with data: {session_data}")
        else:
            print(f"No data found for session {session_id} in collection: {collection_name}")
        return session_data
    except Exception as e:
        print(f"Error while retrieving session from {collection_name}: {str(e)}")
        raise e
