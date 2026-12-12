"""Vercel entry point for the PrismPDF HTTP handler."""

from urllib.parse import parse_qsl, urlencode, urlsplit

from server import PrismHandler


class handler(PrismHandler):
    """Vercel Python function handler for all rewritten requests."""

    def parse_request(self) -> bool:
        """Restore the public path forwarded by vercel.json's rewrite."""
        if not super().parse_request():
            return False

        parsed = urlsplit(self.path)
        params = parse_qsl(parsed.query, keep_blank_values=True)
        original_path = next(
            (value for key, value in params if key == "__vercel_original_path"),
            None,
        )
        if original_path is None:
            return True

        remaining_query = urlencode(
            [(key, value) for key, value in params if key != "__vercel_original_path"]
        )
        self.path = original_path or "/"
        if remaining_query:
            self.path += f"?{remaining_query}"
        return True

