from .geometry import stencil_text

def designs():
    for n in range(1,27):
        cuts, bridges = stencil_text(str(n))
        yield f'number-{n:02}', cuts, bridges
