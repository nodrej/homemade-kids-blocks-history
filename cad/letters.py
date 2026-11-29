import string
from .geometry import stencil_text

def designs():
    for prefix, alphabet in [('upper',string.ascii_uppercase), ('lower',string.ascii_lowercase)]:
        for letter in alphabet:
            cuts, bridges = stencil_text(letter)
            yield f'{prefix}-{letter}', cuts, bridges
