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
    """
    Create a Google API service instance with OAuth2 authentication.

    Args:
        client_secret_file: Path to the client secret JSON file
        api_name: Name of the API (e.g., 'youtube')
        api_version: Version of the API (e.g., 'v3')
        *scopes: Variable length argument list of OAuth2 scopes
        prefix: Optional prefix for token file naming

    Returns:
        Authorized Google API service instance
    """
    # Setup directories and files
    working_dir = os.getcwd()
    token_dir = 'token_files'
    token_file = f'token_{api_name}_{api_version}{prefix}.json'

    # Ensure token directory exists
    os.makedirs(os.path.join(working_dir, token_dir), exist_ok=True)

    # Convert scopes to list
    SCOPES = [scope for scope in scopes]

    creds = None
    token_path = os.path.join(working_dir, token_dir, token_file)

    # Load existing credentials if available
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        logger.debug(f"Loaded existing credentials from {token_file}")

    # Refresh or obtain new credentials if needed
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            logger.info("Refreshing expired credentials")
            creds.refresh(Request())
        else:
            logger.info("Obtaining new credentials")
            flow = InstalledAppFlow.from_client_secrets_file(client_secret_file, SCOPES)
            creds = flow.run_local_server(port=0)

        # Save credentials for future use
        with open(token_path, 'w') as token:
            token.write(creds.to_json())
            logger.info(f"Saved credentials to {token_file}")

    try:
        service = build(api_name, api_version, credentials=creds, static_discovery=False)
        logger.info(f"{api_name} {api_version} service created successfully")
        return service
    except Exception as e:
        logger.error(f"Failed to create service instance for {api_name} {api_version}")
        logger.exception(e)
        # Remove potentially corrupted token file
        if os.path.exists(token_path):
            os.remove(token_path)
            logger.warning(f"Removed corrupted token file: {token_file}")
        raise
