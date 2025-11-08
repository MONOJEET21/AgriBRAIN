import weaviate
from weaviate.embedded import EmbeddedOptions
from typing import Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

class WeaviateHandler:
    def __init__(self):
        from typing import Dict, Any
        import os
        from dotenv import load_dotenv
        from pathlib import Path
        import json

        load_dotenv()


        class WeaviateHandler:
            def __init__(self):
                # Attempt to initialize weaviate embedded client, but fall back gracefully
                try:
                    import weaviate
                    from weaviate.embedded import EmbeddedOptions
                    self.client = weaviate.WeaviateClient(
                        embedded_options=EmbeddedOptions()
                    )
                    try:
                        self._create_schema()
                    except Exception as e:
                        print(f"Weaviate schema creation warning: {e}")
                except Exception as e:
                    print(f"Weaviate embedded init failed or not supported; falling back to file storage: {e}")
                    self.client = None
                    # ensure fallback storage path
                    self._fallback_path = Path(os.getcwd()) / 'weaviate_fallback.ndjson'

            def _create_schema(self):
                """Create the schema for Arduino data if it doesn't exist"""
                schema = {
                    "class": "ArduinoData",
                    "properties": [
                        {
                            "name": "original_data",
                            "dataType": ["text"],
                        },
                        {
                            "name": "analysis",
                            "dataType": ["text"],
                        },
                        {
                            "name": "timestamp",
                            "dataType": ["date"],
                        }
                    ]
                }

                try:
                    self.client.collections.create(schema)
                except Exception as e:
                    print(f"Schema creation error (might already exist): {e}")

            def store_data(self, data: Dict[str, Any]):
                """Store processed data in Weaviate or fallback to a local NDJSON file."""
                if self.client is None:
                    try:
                        entry = {
                            "original_data": str(data.get("original_data", "")),
                            "analysis": data.get("analysis", ""),
                            "timestamp": data.get("timestamp", "")
                        }
                        with open(self._fallback_path, 'a', encoding='utf-8') as fh:
                            fh.write(json.dumps(entry) + "\n")
                        return True
                    except Exception as e:
                        print(f"Fallback store error: {e}")
                        return False

                try:
                    collection = self.client.collections.get("ArduinoData")
                    collection.data.insert({
                        "original_data": str(data.get("original_data", "")),
                        "analysis": data.get("analysis", ""),
                        "timestamp": data.get("timestamp", "")
                    })
                    return True
                except Exception as e:
                    print(f"Error storing data in Weaviate: {e}")
                    return False

            def query_data(self, query: str) -> list:
                """Query data from Weaviate (fallback returns empty list)."""
                if self.client is None:
                    print("Weaviate not available; query_data returns empty list")
                    return []
                try:
                    collection = self.client.collections.get("ArduinoData")
                    results = (collection.query
                        .near_text(query)
                        .with_limit(10)
                        .do()
                    )
                    return results.objects
                except Exception as e:
                    print(f"Error querying Weaviate: {e}")
                    return []