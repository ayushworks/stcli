"""
Stripe API client for stcli.
Thin wrapper around the Stripe REST API.
All responses are returned as dicts.
All errors raise StripeAPIError.
"""

import sys
import json
from typing import Optional
import urllib.request
import urllib.parse
import urllib.error


BASE_URL = "https://api.stripe.com/v1"


class StripeAPIError(Exception):
    """Raised when Stripe returns an error response."""

    def __init__(self, message: str, status_code: int = None, error_type: str = None):
        super().__init__(message)
        self.status_code = status_code
        self.error_type = error_type


class StripeClient:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def _request(self, method: str, path: str, params: dict = None) -> dict:
        """
        Make an authenticated request to the Stripe API.
        GET params are encoded as query string.
        Returns parsed JSON response.
        """
        url = f"{BASE_URL}{path}"

        # Flatten nested params for Stripe's form encoding
        if params:
            # Remove None values
            params = {k: v for k, v in params.items() if v is not None}

        if method == "GET" and params:
            url = f"{url}?{urllib.parse.urlencode(params)}"
            data = None
        elif method == "POST" and params:
            data = urllib.parse.urlencode(params).encode("utf-8")
        else:
            data = None

        import base64
        credentials = base64.b64encode(f"{self.api_key}:".encode()).decode()

        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Authorization": f"Basic {credentials}",
                "Content-Type": "application/x-www-form-urlencoded",
                "Stripe-Version": "2024-06-20",
            },
            method=method,
        )

        try:
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            error_body = json.loads(e.read().decode("utf-8"))
            error = error_body.get("error", {})
            raise StripeAPIError(
                message=error.get("message", "Unknown Stripe error"),
                status_code=e.code,
                error_type=error.get("type"),
            )
        except urllib.error.URLError as e:
            raise StripeAPIError(f"Network error: {e.reason}")

    # -------------------------------------------------------------------------
    # Balance
    # -------------------------------------------------------------------------

    def get_balance(self) -> dict:
        return self._request("GET", "/balance")

    # -------------------------------------------------------------------------
    # Customers
    # -------------------------------------------------------------------------

    def list_customers(
        self,
        limit: int = 10,
        email: str = None,
        starting_after: str = None,
    ) -> dict:
        params = {"limit": limit}
        if email:
            params["email"] = email
        if starting_after:
            params["starting_after"] = starting_after
        return self._request("GET", "/customers", params)

    def get_customer(self, customer_id: str) -> dict:
        return self._request("GET", f"/customers/{customer_id}")

    def search_customers(self, query: str, limit: int = 10) -> dict:
        """
        Search customers using Stripe's search API.
        Supports queries like: email:'user@example.com' name:'John'
        """
        params = {"query": query, "limit": limit}
        return self._request("GET", "/customers/search", params)

    # -------------------------------------------------------------------------
    # Charges
    # -------------------------------------------------------------------------

    def list_charges(
        self,
        limit: int = 10,
        customer: str = None,
        created_gte: int = None,
        created_lte: int = None,
        starting_after: str = None,
        status: str = None,
    ) -> dict:
        params = {"limit": limit}
        if customer:
            params["customer"] = customer
        if created_gte:
            params["created[gte]"] = created_gte
        if created_lte:
            params["created[lte]"] = created_lte
        if starting_after:
            params["starting_after"] = starting_after
        if status:
            params["status"] = status
        return self._request("GET", "/charges", params)

    def get_charge(self, charge_id: str) -> dict:
        return self._request("GET", f"/charges/{charge_id}")