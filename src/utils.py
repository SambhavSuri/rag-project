import weaviate
import weaviate.classes as wvc
from src.config import config

def get_weaviate_client():
    """Initializes and returns a Weaviate client using v4 syntax."""
    headers = {}
    
    # Weaviate's text2vec-openai module expects standard OpenAI headers
    # Even when using Azure OpenAI, we pass the API key in the standard format
    if config.is_azure_openai:
        headers["X-OpenAI-Api-Key"] = config.AZURE_OPENAI_API_KEY
        # We'll configure the Azure endpoint in the vectorizer config, not headers
    elif config.OPENAI_API_KEY:
        headers["X-OpenAI-Api-Key"] = config.OPENAI_API_KEY
    
    # Configure timeouts for better cloud connectivity
    timeout_config = wvc.init.Timeout(
        init=60,  # Increased init timeout for cloud connections
        query=45,  # Longer query timeout
        insert=300  # Very long insert timeout for batch operations
    )
    
    additional_config = wvc.init.AdditionalConfig(
        timeout=timeout_config
    )
    
    if config.WEAVIATE_API_KEY:
        # For Weaviate Cloud Services
        print("Connecting to Weaviate Cloud...")
        client = weaviate.connect_to_weaviate_cloud(
            cluster_url=config.WEAVIATE_URL,
            auth_credentials=weaviate.auth.AuthApiKey(config.WEAVIATE_API_KEY),
            headers=headers,
            additional_config=additional_config,
            skip_init_checks=True  # Skip init checks for better cloud reliability
        )
        print("Connected to Weaviate Cloud successfully")
    else:
        # For local Weaviate instance
        url = config.WEAVIATE_URL.replace("http://", "").replace("https://", "")
        # Split host and port if port is specified
        if ":" in url:
            host, port = url.split(":", 1)
            port = int(port)
        else:
            host = url
            port = 8080  # Default Weaviate port
            
        client = weaviate.connect_to_local(
            host=host,
            port=port,
            headers=headers,
            additional_config=additional_config,
            skip_init_checks=False  # Keep init checks for local instances
        )

    # Try to verify connection, but don't fail if skip_init_checks was used
    try:
        if not client.is_live():
            raise Exception(f"Weaviate is not live at {config.WEAVIATE_URL}. Please ensure your Weaviate instance is running.")
    except Exception as e:
        if config.WEAVIATE_API_KEY:
            # For cloud instances, just warn but continue
            print(f"Warning: Could not verify Weaviate connection: {e}")
            print("Continuing with cloud instance (this is normal with skip_init_checks=True)")
        else:
            # For local instances, fail
            raise e
    
    print(f"Successfully connected to Weaviate at {config.WEAVIATE_URL}")
    return client

def delete_weaviate_class_if_exists(client, class_name: str):
    """Deletes a Weaviate class if it exists using v4 syntax."""
    try:
        if client.collections.exists(class_name):
            client.collections.delete(class_name)
            print(f"Deleted existing Weaviate class: {class_name}")
        else:
            print(f"Weaviate class '{class_name}' not found, proceeding with creation.")
    except Exception as e:
        print(f"Error checking/deleting class '{class_name}': {e}")
        # Continue anyway as the class might not exist