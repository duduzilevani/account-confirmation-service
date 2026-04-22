# cyberark.py
import socket
import urllib3
import getpass
import requests


from typing import Union

from requests import Response
from urllib3.exceptions import InsecureRequestWarning


class AuthenticationFailureException(Exception):
    """ Raised when an authentication failure occurs. """


class CyberarkException(Exception):
    """ Raised when the APP_ID or USERNAME to the CyberARK
        vault is invalid.
    """


EPV = "https://epvault.za.sbicdirectory.com"


def change_credentials(
        access_token: str,
        account_id: str,
        new_credentials: str,
        verify: Union[str, bool] = None
) -> Response:
    """ Changes the credentials associed with the credential's ID

        Parameters:
         - access_token (str): an access token
         - account_id (str): the account's ID as provided by the
         get_ids() method
         - verify: the path to a CA_BUNDLE file or directory with
         certificates of trusted CAs
    """
    urllib3.disable_warnings(InsecureRequestWarning)
    return requests.post(
        url=f"{EPV}/passwordvault/api/accounts/{account_id}/password/update",
        headers={"Authorization": access_token},
        json={
            "ChangeEntireGroup": False,
            "NewCredentials": new_credentials
        },
        verify=verify if verify else False
    )


def get_access_token(username: str, password: str, verify: Union[str, bool] = None) -> str:
    """ Logs in to CyberArk and returns the applicable access
        token.

        Parameters:
         - username (str): a username
         - password (str): a password
         - verify: the path to a CA_BUNDLE file or directory with
         certificates of trusted CAs
    """
    urllib3.disable_warnings(InsecureRequestWarning)
    response = requests.post(
        url=f"{EPV}/passwordvault/api/Auth/cyberark/logon",
        json={
            "username": username,
            "password": password
        },
        verify=verify if verify else False
    )
    if response.status_code != 200:
        raise AuthenticationFailureException(response.json()["ErrorMessage"])
    return response.text[1:-1]


def get_accounts(access_token: str, verify: Union[str, bool] = None) -> dict:
    """ Returns a dictionary representation of the accounts
        in the vault.

        Parameters:
         - username (str): a username
         - password (str): a password
         - verify: the path to a CA_BUNDLE file or directory with
         certificates of trusted CAs
    """
    urllib3.disable_warnings(InsecureRequestWarning)
    response = requests.get(
        url=f"{EPV}/passwordvault/api/accounts",
        headers={"Authorization": access_token},
        verify=verify if verify else False
    )
    if response.status_code != 200:
        raise CyberarkException(response.json()["ErrorMessage"])
    return response.json()


def get_credentials(app_id: str, username: str, verify: Union[str, bool] = None) -> str:
    """ Retrieves the password associated with the provided
        username and password

        Parameters:
         - app_id (str): the APP ID to the vault in which the password
         is stored
         - username (str): the username used to identify the desired
         password
         - verify: the path to a CA_BUNDLE file or directory with
         certificates of trusted CAs

        Raises an InvalidQueryParametersException if the provided
        APP ID or username is invalid.
    """
    urllib3.disable_warnings(InsecureRequestWarning)
    reason = f"{socket.gethostname()}/{getpass.getuser()}"
    response = requests.get(
        url=f"{EPV}/AIMWebService/api/Accounts?AppID={app_id}&Username={username}&Reason={reason}",
        verify=verify if verify else False
    )
    response_body = response.json()

    try:
        content = response_body["Content"]
    except KeyError:
        raise CyberarkException(response_body["ErrorMsg"])
    else:
        return content
