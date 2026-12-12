from pymongo import MongoClient
from bson.objectid import ObjectId


class AnimalShelter:
    """CRUD operations for the AAC animal shelter MongoDB collection."""

    def __init__(self, username, password):
        """
        Initialize the MongoDB connection.

        Parameters:
        username: MongoDB username
        password: MongoDB password
        """

        # Connection variables
        self.username = username
        self.password = password
        self.host = "localhost"
        self.port = 27017

        # MongoDB connection string with authentication
        self.client = MongoClient(
            "mongodb://%s:%s@%s:%s/?authSource=admin"
            % (self.username, self.password, self.host, self.port)
        )

        # Select database and collection
        self.database = self.client["aac"]
        self.collection = self.database["animals"]

    def create(self, data):
        """
        Insert a document into the MongoDB collection.

        Parameters:
        data: dictionary containing the document to insert

        Returns:
        True if insert is successful, otherwise False
        """

        if data is not None:
            try:
                insert_result = self.collection.insert_one(data)
                return insert_result.acknowledged
            except Exception as error:
                print("An error occurred during create:", error)
                return False
        else:
            raise Exception("Nothing to save because data parameter is empty.")

    def read(self, query):
        """
        Query documents from the MongoDB collection.

        Parameters:
        query: dictionary containing the key/value lookup pair

        Returns:
        A list of matching documents, or an empty list if no results are found
        """

        if query is not None:
            try:
                cursor = self.collection.find(query)
                return list(cursor)
            except Exception as error:
                print("An error occurred during read:", error)
                return []
        else:
            raise Exception("Nothing to read because query parameter is empty.")

    def update(self, query, new_values):
        """
        Update document(s) in the MongoDB collection.

        Parameters:
        query: dictionary containing the key/value lookup pair
        new_values: dictionary containing the values to update

        Returns:
        The number of documents modified
        """

        if query is not None and new_values is not None:
            try:
                update_result = self.collection.update_many(query, {"$set": new_values})
                return update_result.modified_count
            except Exception as error:
                print("An error occurred during update:", error)
                return 0
        else:
            raise Exception("Query and new values are required for update.")

    def delete(self, query):
        """
        Delete document(s) from the MongoDB collection.

        Parameters:
        query: dictionary containing the key/value lookup pair

        Returns:
        The number of documents deleted
        """

        if query is not None:
            try:
                delete_result = self.collection.delete_many(query)
                return delete_result.deleted_count
            except Exception as error:
                print("An error occurred during delete:", error)
                return 0
        else:
            raise Exception("Nothing to delete because query parameter is empty.")