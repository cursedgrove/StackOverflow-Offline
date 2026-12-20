import html,os
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.expanduser("~/Desktop/StackOverflow-Offline")
def page(title,body,root,section="",tree="",path=""):
    """root: '../' for each folder below the top. tree/path: which side menu to show, and where we are in it."""
    e=html.escape; t=f'<script src="{root}nav-{tree}.js"></script>' if tree else ""
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><link rel="stylesheet" href="{root}style.css"></head>'
            f'<body data-root="{root}" data-section="{section}" data-tree="{tree}" data-path="{e(path)}"><main>{body}</main>{t}<script src="{root}site.js"></script></body></html>')
