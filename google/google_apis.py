import os
import logging
from rich.logging import RichHandler
from rich.console import Console
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

logging.getLogger('googleapiclient.discovery').setLevel(logging.ERROR)
logging.getLogger("openai").setLevel(logging.ERROR)
logging.getLogger("httplib").setLevel(logging.ERROR)

def setup_logger(Logger_name: str = None):
    if Logger_name is None:
        Logger_name = __name__

    console = Console()
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(console=console, rich_tracebacks=False)]
    )
    logger = logging.getLogger(Logger_name)
    return logger

logger = setup_logger('GoogleTool')

def create_service(client_secret_file, api_name, api_version, *scopes, prefix=''):
    if os.path.exists(os.path.join(working_dir, token_dir, token_file)):
        creds = Credentials.from_authorized_user_file(
            os.path.join(working_dir, token_dir, token_file), SCOPES
        )
        logger.debug(f"Loaded existing credentials from {token_file}")

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            logger.info("Refreshing expired credentials")
            creds.refresh(Request())
        else:
            logger.info("Obtaining new credentials")
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(os.path.join(working_dir, token_dir, token_file), 'w') as token:
            token.write(creds.to_json())
            logger.info(f"Saved credentials to {token_file}")

    try:
        service = build(API_SERVICE_NAME, API_VERSION, credentials=creds, static_discovery=False)
        logger.info(f"{API_SERVICE_NAME} {API_VERSION} service created successfully")
        return service
    except Exception as e:
        logger.error(f"Failed to create service instance for {API_SERVICE_NAME}")
        logger.exception(e)
        os.remove(os.path.join(working_dir, token_dir, token_file))
        logger.warning
