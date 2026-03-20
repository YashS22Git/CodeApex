import struct

def what(file, h=None):
    """Minimal polyfill for the removed imghdr module in Python 3.13."""
    if h is None:
        if isinstance(file, (str, bytes)):
            with open(file, 'rb') as f:
                h = f.read(32)
        else:
            location = file.tell()
            h = file.read(32)
            file.seek(location)

    # JPEG
    if h.startswith(b'\xff\xd8'):
        return 'jpeg'
    # PNG
    if h.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png'
    # GIF
    if h[:6] in (b'GIF87a', b'GIF89a'):
        return 'gif'
    # TIFF
    if h[:2] in (b'MM', b'II'):
        return 'tiff'
    # WEBP
    if h.startswith(b'RIFF') and h[8:12] == b'WEBP':
        return 'webp'
    
    return None

def tests():
    return [] # Compatibility placeholder
