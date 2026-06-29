"""
SSL Certificate Configuration for yfinance and requests library.

This module ensures that SSL certificate verification works correctly
on all platforms by properly configuring the certifi certificate bundle.
"""

import os
import ssl
import sys
import logging

logger = logging.getLogger(__name__)


def configure_ssl():
    """
    Configure SSL certificates for HTTPS connections.
    
    This function:
    1. Installs certifi if available
    2. Sets environment variables for certificate bundle
    3. Creates proper SSL context
    4. Works around platform-specific issues (especially Windows)
    """
    
    try:
        import certifi
        
        cert_path = certifi.where()
        
        # Set environment variables for requests library and urllib3
        os.environ['SSL_CERT_FILE'] = cert_path
        os.environ['REQUESTS_CA_BUNDLE'] = cert_path
        
        # CRITICAL FIX: Remove any conflicting certificate paths
        # This is necessary because some systems (like those with PostgreSQL)
        # may have invalid certificate paths set
        if 'CURL_CA_BUNDLE' in os.environ:
            del os.environ['CURL_CA_BUNDLE']
        
        # Create default HTTPS context with certifi certificates
        ssl._create_default_https_context = ssl.create_default_context(
            cafile=cert_path
        )
        
        logger.info(f"✓ SSL certificates configured successfully")
        logger.info(f"  Certificate bundle: {cert_path}")
        logger.info(f"  Platform: {sys.platform}")
        
        return True
        
    except ImportError:
        logger.error("✗ certifi package not installed")
        logger.error("  Install with: pip install certifi")
        return False
        
    except Exception as e:
        logger.error(f"✗ SSL configuration failed: {e}")
        logger.warning("  SSL verification may fail for HTTPS connections")
        return False


def get_ssl_verify():
    """
    Get the SSL verification parameter for requests library.
    
    Returns:
        str: Path to CA bundle file, or True for default verification
    """
    try:
        import certifi
        return certifi.where()
    except:
        return True


def get_requests_session():
    """
    Create a requests Session with proper SSL configuration.
    
    Returns:
        requests.Session: Configured session with SSL verification
    """
    import requests
    
    session = requests.Session()
    try:
        import certifi
        session.verify = certifi.where()
    except:
        session.verify = True  # Use default verification
    
    return session


# Initialize SSL configuration on module import
configure_ssl()
