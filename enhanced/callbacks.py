"""
Dashboard interactions.

Normal mode:
- MongoDB pagination and validated sorting.
- Database aggregation across the full rescue profile.

Nearest mode:
- Full candidate search using the existing bounded heap.
- Browser paging and sorting of the bounded result set.
"""

import logging

import dash_leaflet as dl
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, State, ctx, html
from dash.dash_table.Format import Format, Scheme

from nearest import InvalidSearchInputError
from repository import DatabaseAccessError, InvalidTableOptionsError
from service import (
    InvalidRescueProfileError,
    PREFERRED_COLUMNS,
    RescueService,
    get_coordinates,
)


logger = logging.getLogger(__name__)


def make_table_columns(column_names):
    """Create display columns with readable distance formatting."""

    columns = []

    for column in column_names:
        definition = {
            "name": column,
            "id": column,
            "deletable": False,
        }

        if column == "distance_km":
            definition.update(
                {
                    "name": "Distance (km)",
                    "type": "numeric",
                    "format": Format(
                        precision=3,
                        scheme=Scheme.fixed,
                    ),
                }
            )

        columns.append(definition)

    return columns


def build_breed_summary_figure(breed_counts):
    """Chart precomputed counts without expanding them into records."""

    if not breed_counts:
        figure = px.pie(title="No matching animals")
        figure.add_annotation(
            text="No records available for this view.",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
        )
    else:
        # Combine duplicate labels defensively and establish a
        # deterministic order for equal counts.
        combined = {}

        for item in breed_counts:
            breed = item["breed"]
            combined[breed] = (
                combined.get(breed, 0) + int(item["count"])
            )

        ordered = sorted(
            combined.items(),
            key=lambda item: (-item[1], item[0]),
        )
        displayed = ordered[:8]
        other_count = sum(count for _, count in ordered[8:])

        if other_count:
            displayed.append(("Other breeds", other_count))

        total = sum(combined.values())
        chart_data = pd.DataFrame(
            displayed,
            columns=["Breed", "Count"],
        )

        figure = px.pie(
            chart_data,
            names="Breed",
            values="Count",
            hole=0.25,
            title=f"Breed distribution: {total:,} animals",
        )
        figure.update_traces(
            textinfo="percent",
            textposition="inside",
        )

    figure.update_layout(
        height=330,
        margin={"l": 10, "r": 10, "t": 45, "b": 10},
        legend={"font": {"size": 10}},
    )

    return figure


def build_breed_figure(rows):
    """
    Chart a bounded set of display records.

    Used for nearest results and retained for existing helper tests.
    Normal profile charts use database aggregation instead.
    """

    if not rows:
        return build_breed_summary_figure([])

    frame = pd.DataFrame.from_records(rows)

    if "breed" in frame.columns:
        breeds = frame["breed"]
    else:
        breeds = pd.Series(
            ["Unknown breed"] * len(frame),
            dtype="object",
        )

    counts = (
        breeds.fillna("Unknown breed")
        .replace("", "Unknown breed")
        .value_counts()
    )

    return build_breed_summary_figure(
        [
            {"breed": breed, "count": int(count)}
            for breed, count in counts.items()
        ]
    )


def build_animal_map(rows, selected_indices):
    """Display an animal from the table's current virtual order."""

    if not rows:
        return html.P(
            "No matching animals to display on the map."
        )

    row_index = selected_indices[0] if selected_indices else 0

    if (
        not isinstance(row_index, int)
        or row_index < 0
        or row_index >= len(rows)
    ):
        row_index = 0

    animal = rows[row_index]
    coordinates = get_coordinates(animal)

    if coordinates is None:
        return html.P(
            "The selected animal has no valid location coordinates."
        )

    latitude, longitude = coordinates
    animal_name = str(animal.get("name") or "Unnamed animal")
    animal_breed = str(animal.get("breed") or "Unknown breed")
    animal_id = str(animal.get("animal_id") or "Unknown ID")

    return [
        html.P(
            f"{animal_name} | {animal_id}",
            style={
                "fontSize": "13px",
                "margin": "0 0 6px 0",
            },
        ),
        dl.Map(
            center=[latitude, longitude],
            zoom=10,
            style={
                "width": "100%",
                "height": "310px",
            },
            children=[
                dl.TileLayer(),
                dl.Marker(
                    position=[latitude, longitude],
                    children=[
                        dl.Tooltip(animal_breed),
                        dl.Popup(
                            [
                                html.H3("Animal Name"),
                                html.P(animal_name),
                                html.P(f"Animal ID: {animal_id}"),
                                html.P(f"Breed: {animal_breed}"),
                            ]
                        ),
                    ],
                ),
            ],
        ),
    ]


def empty_dashboard_response(message):
    """Clear records, cached nearest results, chart, and controls."""

    return (
        [],
        make_table_columns(PREFERRED_COLUMNS),
        [],
        0,
        0,
        [],
        "custom",
        "custom",
        message,
        None,
        build_breed_summary_figure([]),
    )


def register_callbacks(app: Dash, service: RescueService) -> None:
    """Register normal paginated and bounded nearest-result views."""

    @app.callback(
        [
            Output("datatable-id", "data"),
            Output("datatable-id", "columns"),
            Output("datatable-id", "selected_rows"),
            Output("datatable-id", "page_current"),
            Output("datatable-id", "page_count"),
            Output("datatable-id", "sort_by"),
            Output("datatable-id", "page_action"),
            Output("datatable-id", "sort_action"),
            Output("record-count", "children"),
            Output("nearest-results", "data"),
            Output("breed-chart", "figure"),
        ],
        [
            Input("filter-type", "value"),
            Input("search-button", "n_clicks"),
            Input("clear-search-button", "n_clicks"),
            Input("datatable-id", "page_current"),
            Input("datatable-id", "page_size"),
            Input("datatable-id", "sort_by"),
        ],
        [
            State("search-latitude", "value"),
            State("search-longitude", "value"),
            State("search-radius", "value"),
            State("search-limit", "value"),
            State("nearest-results", "data"),
        ],
    )
    def update_dashboard(
        filter_type,
        search_clicks,
        clear_clicks,
        page_current,
        page_size,
        sort_by,
        latitude,
        longitude,
        radius_km,
        limit,
        nearest_state,
    ):
        """
        Coordinate view changes.

        Search settings are State: editing them does not query MongoDB.
        Profile changes and Clear Search restore database paging.

        Page/sort changes in nearest mode reuse the bounded result set
        rather than running the candidate search again.
        """

        triggered = set(ctx.triggered_prop_ids)

        searching = "search-button.n_clicks" in triggered
        restoring = (
            not triggered
            or "filter-type.value" in triggered
            or "clear-search-button.n_clicks" in triggered
        )
        sort_changed = "datatable-id.sort_by" in triggered
        size_changed = "datatable-id.page_size" in triggered

        if restoring:
            nearest_state = None
            page_current = 0
            sort_by = []

        elif searching:
            nearest_state = None
            page_current = 0
            sort_by = []

        elif sort_changed or size_changed:
            page_current = 0

        try:
            if searching:
                result = service.search_nearest(
                    filter_type,
                    latitude,
                    longitude,
                    radius_km,
                    limit,
                )

                nearest_state = {
                    "profile": filter_type,
                    "records": result.records,
                    "columns": result.columns,
                    "label": result.label,
                }

            if (
                nearest_state is not None
                and nearest_state.get("profile") == filter_type
            ):
                # This cache is used only for bounded presentation.
                # It never supplies a MongoDB query.
                records = nearest_state["records"]
                columns = (
                    nearest_state["columns"]
                    or list(PREFERRED_COLUMNS)
                )

                message = (
                    f"{nearest_state['label']}: "
                    f"{len(records):,} records returned. "
                    "Results start in nearest-first order. "
                    "Distances use recorded outcome locations."
                )

                if not records:
                    message += (
                        " No valid recorded locations were found "
                        "within the search radius."
                    )

                return (
                    records,
                    make_table_columns(columns),
                    [0] if records else [],
                    page_current,
                    None,
                    sort_by or [],
                    "native",
                    "native",
                    message,
                    nearest_state,
                    build_breed_figure(records),
                )

            result = service.load_page(
                filter_type,
                page_current,
                page_size,
                sort_by,
            )

            if result.total_count:
                first_record = (
                    result.page_current * result.page_size + 1
                )
                last_record = (
                    result.page_current * result.page_size
                    + result.count
                )
                message = (
                    f"{result.label}: showing records "
                    f"{first_record:,}–{last_record:,} of "
                    f"{result.total_count:,}. "
                    "Table paging and sorting run in MongoDB. "
                    "The chart summarizes all matching records."
                )
            else:
                message = (
                    f"{result.label}: 0 matching records. "
                    "No animals match this rescue profile."
                )

            return (
                result.records,
                make_table_columns(
                    result.columns or list(PREFERRED_COLUMNS)
                ),
                [0] if result.records else [],
                result.page_current,
                result.page_count,
                sort_by or [],
                "custom",
                "custom",
                message,
                None,
                build_breed_summary_figure(result.breed_counts),
            )

        except InvalidRescueProfileError:
            logger.warning(
                "An unsupported rescue profile was requested."
            )
            return empty_dashboard_response(
                "Please select a supported rescue profile."
            )

        except (InvalidSearchInputError, InvalidTableOptionsError) as error:
            return empty_dashboard_response(str(error))

        except DatabaseAccessError:
            logger.error(
                "The dashboard could not load animal records."
            )
            return empty_dashboard_response(
                "Animal records could not be loaded. "
                "Check the database service and configuration. "
                "Click Clear Search to retry."
            )

    @app.callback(
        Output("map-id", "children"),
        [
            Input("datatable-id", "derived_virtual_data"),
            Input(
                "datatable-id",
                "derived_virtual_selected_rows",
            ),
            Input("datatable-id", "data"),
        ],
    )
    def update_map(view_data, selected_indices, table_data):
        """Use the current page or native virtual result order."""

        rows = table_data if view_data is None else view_data

        return build_animal_map(
            rows or [],
            selected_indices or [],
        )