import chromadb
from schema_loader import get_all_schemas
from sentence_transformers import SentenceTransformer

CHROMA_DB_DIR = "./chroma_db"
COLLECTION_NAME = "flower_shop_schema"

def get_chroma_collection():
    client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
    collection = client.get_or_create_collection(name=COLLECTION_NAME , metadata = {"hnsw:space": "cosine"})
    return collection


def index_schema():
    model = SentenceTransformer('all-MiniLM-L6-v2')
    collection = get_chroma_collection()
    schemas = get_all_schemas()

    for schema in schemas:
        vector = model.encode(schema["text"]).tolist()

        collection.upsert(
            ids = [schema["id"]],
            documents = [schema["text"]],
            embeddings = [vector]
        )
        
    print(f"indexed {len(schemas)} schemas into ChromaDB collection '{COLLECTION_NAME}'")   
    print(f"total documents in ChromaDB: {collection.count()}")
