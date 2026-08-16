def initialize_rag_engine():
    """Initialize the RAG engine with SMU ICT data using local embeddings"""
    try:
        from llama_index.core import SimpleDirectoryReader, VectorStoreIndex
        from llama_index.core import Settings
        from llama_index.embeddings.huggingface import HuggingFaceEmbedding
        
        # Use a free local embedding model
        # This will download a small, fast model (~33MB) that runs locally
        Settings.embed_model = HuggingFaceEmbedding(
            model_name="BAAI/bge-small-en-v1.5",  # Small, fast, good for English
            model_kwargs={"device": "cpu"},      # Use CPU (change to "cuda" for GPU)
            embed_batch_size=10                   # Process in batches
        )
        
        logger.info("Using local embedding model: BAAI/bge-small-en-v1.5")
        
        # Load documents from data folder
        data_folder = "../data"
        if os.path.exists(data_folder):
            logger.info(f"Loading documents from {data_folder}")
            documents = SimpleDirectoryReader(data_folder).load_data()
            
            # Create index
            if documents:
                logger.info(f"Loaded {len(documents)} documents")
                index = VectorStoreIndex.from_documents(documents)
                global query_engine
                query_engine = index.as_query_engine()
                logger.info("RAG engine initialized successfully with local embeddings")
                return True
        return False
    except Exception as e:
        logger.error(f"Error initializing RAG engine: {e}")
        logger.warning("Will use fallback responses instead")
        return False