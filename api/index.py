"""Vercel entry point for the PrismPDF HTTP handler."""

from server import PrismHandler


class handler(PrismHandler):
    """Vercel Python function handler for all rewritten requests."""

