import os
from langchain_openai import ChatOpenAI, OpenAI
from dotenv import load_dotenv

load_dotenv()

class LlmModel():

    # Aquí defines los parámetros para tu modelo, lo que pones en mayusculas son los valores del .env
    # NO COMPARTAS EL .ENV
    _model: str = os.getenv("API_MODEL", "")
    _key: str = os.getenv("API_KEY", "local")
    # ChatOpenAI añade /chat/completions a la URL base.
    _url: str = (
        os.getenv("API_URL", "http://127.0.0.1:8000/v1")
        .rstrip("/")
        .removesuffix("/chat/completions")
    )

    # Creación del modelo si estás usando langchain
    _client: ChatOpenAI = ChatOpenAI(
        model=_model,
        base_url=_url,
        api_key=_key, # type: ignore
    )
    
    def get_model(self) -> ChatOpenAI:
        return self._client
    
    '''
    # Cración de modelo si estás usando langraph
    _langraph_model: ChatOpenAI = ChatOpenAI(
        model=_model,
        base_url=_url,
        api_key=_key, # type: ignore
    )
    
    def get_model(self) -> ChatOpenAI:
        return self._langraph_model
    '''
    
