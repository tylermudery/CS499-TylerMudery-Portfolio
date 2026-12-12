"""
Presentation for the Grazioso Salvare Rescue Dashboard.

Builds the interface without requesting database records.
Normal paging and sorting are handled by server-side callbacks.
"""

import base64
import logging
from pathlib import Path
from typing import Optional

from dash import dash_table, dcc, html

from config import Settings
from nearest import MAX_RADIUS_KM, MAX_RESULTS
from service import FILTER_LABELS, PREFERRED_COLUMNS


logger = logging.getLogger(__name__)


def load_logo_source(logo_path: Path) -> Optional[str]:
    """Load the optional PNG logo as an embedded image."""

    try:
        encoded_logo = base64.b64encode(
            logo_path.read_bytes()
        ).decode("utf-8")
    except OSError:
        logger.warning(
            "The optional dashboard logo could not be loaded."
        )
        return None

    return f"data:image/png;base64,{encoded_logo}"


def build_layout(settings: Settings) -> html.Div:
    """Build the dashboard without performing database requests."""

    logo_source = load_logo_source(settings.logo_path)
    branding = []

    if logo_source is not None:
        branding.append(
            html.A(
                html.Img(
                    src=logo_source,
                    alt="Grazioso Salvare logo",
                    style={
                        "width": "115px",
                        "height": "115px",
                        "objectFit": "contain",
                    },
                ),
                href="https://www.snhu.edu",
                target="_blank",
                rel="noopener noreferrer",
                title="Visit the SNHU homepage",
            )
        )

    branding.append(
        html.Div(
            [
                html.H1(
                    "Grazioso Salvare Rescue Dashboard",
                    style={
                        "margin": "0 0 8px 0",
                        "fontSize": "26px",
                    },
                ),
                html.H3(
                    "Tyler Mudery | CS 499 Enhanced Dashboard",
                    style={
                        "margin": "0",
                        "fontSize": "17px",
                        "color": "#234E70",
                    },
                ),
                html.P(
                    "Explore animal outcomes and identify dogs "
                    "matching rescue-training profiles.",
                    style={"marginBottom": "0"},
                ),
            ]
        )
    )

    input_style = {
        "width": "100%",
        "padding": "8px",
        "boxSizing": "border-box",
    }
    control_style = {
        "flex": "1 1 170px",
        "minWidth": "0",
    }
    button_style = {
        "padding": "9px 16px",
        "cursor": "pointer",
        "border": "1px solid #234E70",
        "borderRadius": "4px",
    }

    search_fields = [
        (
            "Latitude",
            "search-latitude",
            -90,
            90,
            "any",
            30.2672,
        ),
        (
            "Longitude",
            "search-longitude",
            -180,
            180,
            "any",
            -97.7431,
        ),
        (
            "Radius (km)",
            "search-radius",
            0.001,
            MAX_RADIUS_KM,
            "any",
            100,
        ),
        (
            "Maximum Results",
            "search-limit",
            1,
            MAX_RESULTS,
            1,
            10,
        ),
    ]

    return html.Div(
        [
            # Only bounded nearest results are cached in the browser.
            # Normal profile records are retrieved one page at a time.
            dcc.Store(
                id="nearest-results",
                storage_type="memory",
                data=None,
            ),
            html.Div(
                branding,
                style={
                    "display": "flex",
                    "alignItems": "center",
                    "gap": "20px",
                    "flexWrap": "wrap",
                },
            ),
            html.Hr(),
            html.H3(
                "Interactive Rescue Filters",
                style={"margin": "8px 0"},
            ),
            dcc.RadioItems(
                id="filter-type",
                options=[
                    {"label": label, "value": profile}
                    for profile, label in FILTER_LABELS.items()
                ],
                value="reset",
                labelStyle={
                    "display": "inline-block",
                    "marginRight": "20px",
                    "marginBottom": "8px",
                },
                inputStyle={"marginRight": "6px"},
            ),
            html.Div(
                [
                    html.H3(
                        "Nearest Recorded Locations",
                        style={"marginTop": "0"},
                    ),
                    html.P(
                        "Enter a reference location, search radius "
                        "in kilometers, and maximum result count. "
                        "The search checks all records matching "
                        "the selected rescue profile.",
                    ),
                    html.Div(
                        [
                            html.Div(
                                [
                                    html.Label(
                                        label,
                                        htmlFor=component_id,
                                    ),
                                    dcc.Input(
                                        id=component_id,
                                        type="number",
                                        min=minimum,
                                        max=maximum,
                                        step=step,
                                        value=value,
                                        style=input_style,
                                    ),
                                ],
                                style=control_style,
                            )
                            for (
                                label,
                                component_id,
                                minimum,
                                maximum,
                                step,
                                value,
                            ) in search_fields
                        ],
                        style={
                            "display": "flex",
                            "gap": "12px",
                            "flexWrap": "wrap",
                        },
                    ),
                    html.Div(
                        [
                            html.Button(
                                "Find Nearest",
                                id="search-button",
                                n_clicks=0,
                                style={
                                    **button_style,
                                    "backgroundColor": "#234E70",
                                    "color": "white",
                                },
                            ),
                            html.Button(
                                "Clear Search",
                                id="clear-search-button",
                                n_clicks=0,
                                style={
                                    **button_style,
                                    "backgroundColor": "white",
                                    "color": "#234E70",
                                },
                            ),
                        ],
                        style={
                            "display": "flex",
                            "gap": "10px",
                            "flexWrap": "wrap",
                            "marginTop": "12px",
                        },
                    ),
                    html.P(
                        "Distances use recorded outcome coordinates. "
                        "They do not show driving distance, current "
                        "animal locations, availability, or rescue "
                        "suitability. Changing the rescue profile "
                        "clears the search.",
                        style={
                            "fontSize": "12px",
                            "color": "#555555",
                            "marginBottom": "0",
                        },
                    ),
                ],
                style={
                    "padding": "16px",
                    "backgroundColor": "#F4F7FA",
                    "borderRadius": "6px",
                    "margin": "12px 0",
                },
            ),
            html.Div(
                id="record-count",
                children="Waiting to load animal records.",
                role="status",
                style={
                    "fontWeight": "bold",
                    "margin": "8px 0",
                    "color": "#234E70",
                },
            ),
            html.P(
                "Select a row using its radio button to update "
                "the map. In normal mode, sorting applies to all "
                "matching records and the chart summarizes the "
                "full rescue profile. During nearest searching, "
                "the chart summarizes the returned nearest results. "
                "Free-text column filtering is disabled.",
                style={
                    "fontSize": "13px",
                    "margin": "6px 0",
                },
            ),
            dcc.Loading(
                children=dash_table.DataTable(
                    id="datatable-id",
                    columns=[
                        {
                            "name": column,
                            "id": column,
                            "deletable": False,
                        }
                        for column in PREFERRED_COLUMNS
                    ],
                    data=[],
                    row_selectable="single",
                    selected_rows=[],
                    editable=False,
                    row_deletable=False,
                    page_action="custom",
                    page_current=0,
                    page_count=0,
                    page_size=settings.page_size,
                    sort_action="custom",
                    sort_mode="multi",
                    sort_by=[],
                    filter_action="none",
                    style_table={
                        "overflowX": "auto",
                        "width": "100%",
                    },
                    style_cell={
                        "textAlign": "left",
                        "padding": "6px",
                        "fontFamily": "Arial",
                        "fontSize": "12px",
                        "minWidth": "100px",
                        "maxWidth": "220px",
                        "whiteSpace": "normal",
                        "height": "auto",
                    },
                    style_header={
                        "backgroundColor": "#234E70",
                        "color": "white",
                        "fontWeight": "bold",
                    },
                    style_data_conditional=[
                        {
                            "if": {"row_index": "odd"},
                            "backgroundColor": "#F4F7FA",
                        },
                        {
                            "if": {"state": "selected"},
                            "backgroundColor": "#D2F3FF",
                            "border": "1px solid #234E70",
                        },
                    ],
                ),
                type="circle",
            ),
            html.Hr(),
            html.Div(
                [
                    html.Div(
                        [
                            html.H3("Breed Distribution"),
                            dcc.Graph(
                                id="breed-chart",
                                figure={
                                    "data": [],
                                    "layout": {
                                        "title": {
                                            "text": (
                                                "Waiting for animal records"
                                            )
                                        }
                                    },
                                },
                                config={"displayModeBar": False},
                                style={"height": "340px"},
                            ),
                        ],
                        style={
                            "flex": "1 1 420px",
                            "minWidth": "0",
                        },
                    ),
                    html.Div(
                        [
                            html.H3("Selected Animal Location"),
                            html.P(
                                "Map locations are recorded outcome "
                                "coordinates, not verified current "
                                "animal locations.",
                                style={
                                    "fontSize": "12px",
                                    "color": "#555555",
                                },
                            ),
                            html.Div(
                                id="map-id",
                                children=html.P(
                                    "Waiting for animal records."
                                ),
                            ),
                        ],
                        style={
                            "flex": "1 1 420px",
                            "minWidth": "0",
                        },
                    ),
                ],
                style={
                    "display": "flex",
                    "gap": "18px",
                    "flexWrap": "wrap",
                },
            ),
        ],
        style={
            "fontFamily": "Arial",
            "padding": "12px",
            "maxWidth": "1500px",
            "margin": "auto",
            "color": "#202020",
            "backgroundColor": "white",
        },
    )