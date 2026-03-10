from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv("lambdas/chat_websocket/.env", override=True)
import os
import json

from pinecone import Pinecone
from get_vector_embeddings import get_vector_embeddings

SP_PINECONE_NAMESPACE = "api-docs"

def resolve_ref(ref, components):
    ref_path = ref.split('/')
    schema = components
    for part in ref_path[2:]:
        schema = schema.get(part, {})
    return schema

def extract_params(schema, components, prefix=''):
    params = []
    if 'properties' in schema:
        if 'Value' in schema['properties'] and 'items' in schema['properties']['Value']:
            ref_schema = resolve_ref(schema['properties']['Value']['items']['$ref'], components)
            nested_params = extract_params(ref_schema, components, prefix)
            params.extend(nested_params)
        for param_name, param_info in schema['properties'].items():
            full_param_name = f"{prefix}{param_name}"
            param_description = param_info.get('description', '')
            params.append(f"{full_param_name}: {param_description}")
            if 'properties' in param_info:
                nested_params = extract_params(param_info, components, prefix=f"{full_param_name}.")
                params.extend(nested_params)
            elif '$ref' in param_info:
                ref_schema = resolve_ref(param_info['$ref'], components)
                nested_params = extract_params(ref_schema, components, prefix=f"{full_param_name}.")
                params.extend(nested_params)
    return params

def extract_api_info(swagger_spec):
    api_info = []

    components = swagger_spec.get('components', {})
    try:
        server = swagger_spec.get('servers')[0].get('url', 'https://api.ci.spglobal.com')
    except:
        server = 'https://api.ci.spglobal.com'
    for path, path_item in swagger_spec.get('paths', {}).items():
        for method, operation in path_item.items():
            if isinstance(operation, dict):
                endpoint = path
                endpoint_description = operation.get('summary', operation.get('description', ''))

                # Extract request parameters
                request_params = []
                for param in operation.get('parameters', []):
                    param_name = param.get('name', '')
                    param_description = param.get('description', '')
                    request_params.append(f"{param_name} -> {param_description}")

                # Extract response parameters
                response_params = []
                for status_code, response in operation.get('responses', {}).items():
                    if int(status_code) == 200 and 'content' in response and 'application/json' in response['content']:
                        schema = response['content']['application/json'].get('schema', {})
                        if '$ref' in schema:
                            schema = resolve_ref(schema['$ref'], components)
                        response_params.extend(extract_params(schema, components))

                api_info.append({
                    'Endpoint': server+endpoint[1:],
                    'Description': endpoint_description,
                    'Request Params': ";\n".join(request_params),
                    'Response Params': ";\n".join(response_params),
                    "api_key_env": "SP_GLOBAL_COMMODITY_INSIGHTS_TOKEN"
                })

    return api_info

def process_swagger_files(directory):
    all_api_info = []

    for filename in os.listdir(directory):
        if filename.endswith('.json'):
            filepath = os.path.join(directory, filename)
            with open(filepath, 'r', encoding='utf-8') as file:
                # print(filename)
                swagger_spec = json.load(file)
                api_info = extract_api_info(swagger_spec)
                all_api_info.extend(api_info)

    return all_api_info



def write_to_pinecone(apidocs):
    pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
    index = pc.Index('generated-code')

    for apidoc in apidocs:
        vector = get_vector_embeddings(json.dumps(apidoc))
        try:
            index.upsert(vectors=[{"id": apidoc['Endpoint'], "values": vector, "metadata": {"text": json.dumps(apidoc)}}], namespace=SP_PINECONE_NAMESPACE)
        except Exception as e:
            print("Error ingesting apidoc: ", e)
    return "apidoc ingested successfully."


def delete_namespace(namespace):
    pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
    index = pc.Index('generated-code')
    index.delete(delete_all=True,namespace=namespace)


'''
This scraper reads from a directory containing swagger specs of all the S&P endpoints.
It creates a structure out of the files and dumps into pinecone to be used in future. 
'''

# Directory containing the Swagger specification files
swagger_directory = r"C:\Users\ravii\Downloads"

# Process the Swagger files and write the API information to a CSV file
write_to_pinecone(process_swagger_files(swagger_directory))
# delete_namespace(SP_PINECONE_NAMESPACE)

