PRIMARY_COLOR = '#FFFFFF'
DARKER_COLOR = '#EEEEEE'
DARKEST_COLOR = '#CBCACA'

qss = f"""
    QPushButton[cssClass="specialButton"] {{
        color: #000000;
        background: {PRIMARY_COLOR};
        border-radius: 10px;
    }}
    QPushButton[cssClass="specialButton"]:hover {{
        color: #000000;
        background: {DARKER_COLOR};
    }}
    QPushButton[cssClass="specialButton"]:pressed {{
        color: #000000;
        background: {DARKEST_COLOR};
    }}
"""


