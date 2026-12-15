import os
import time

import pandas as pd
import requests
import streamlit as st


API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
)

listings_df = pd.read_csv(
    "data/processed/listing_sample.csv"
)


st.set_page_config(
    page_title="Real Estate Intelligent Search",
    layout="wide"
)

st.title("Real Estate Intelligent Search")

st.write(
    "Search real estate listings using natural language."
)


query = st.text_input(
    "What are you looking for?",
    "3 bed homes in San Diego with a pool"
)


# ------------------------------------------
# Session State
# ------------------------------------------

if "query_count" not in st.session_state:
    st.session_state.query_count = 0

if "latencies" not in st.session_state:
    st.session_state.latencies = []

if "satisfaction" not in st.session_state:
    st.session_state.satisfaction = None

if "has_searched" not in st.session_state:
    st.session_state.has_searched = False


# ------------------------------------------
# Search
# ------------------------------------------

if st.button("Search"):
    start_time = time.time()

    search_response = requests.post(
        f"{API_URL}/search",
        json={
            "query": query,
            "top_k": 5
        }
    )

    parse_response = requests.post(
        f"{API_URL}/parse-query",
        json={
            "query": query
        }
    )

    latency = time.time() - start_time

    st.session_state.query_count += 1
    st.session_state.latencies.append(latency)
    st.session_state.has_searched = True

    if (
        search_response.status_code == 200
        and parse_response.status_code == 200
    ):
        search_data = search_response.json()
        parse_data = parse_response.json()

        # ------------------------------------------
        # Parsed Filters
        # ------------------------------------------

        st.subheader("Parsed Filters")

        st.json(
            parse_data["filters"]
        )

        # ------------------------------------------
        # Side-by-Side Comparison
        # ------------------------------------------

        left_col, right_col = st.columns(2)

        # ------------------------------------------
        # Semantic Search
        # ------------------------------------------

        with left_col:
            st.subheader("Semantic Search Results")

            for i, result in enumerate(
                search_data["results"],
                start=1
            ):
                st.markdown(
                    f"### Result {i}"
                )

                remark = result.get(
                    "remark",
                    ""
                )

                summary_response = requests.post(
                    f"{API_URL}/summarize",
                    json={
                        "text": remark,
                        "beds": parse_data[
                            "filters"
                        ].get(
                            "bedrooms"
                        ),
                        "baths": None,
                        "price": None,
                        "city": parse_data[
                            "filters"
                        ].get(
                            "city"
                        )
                    }
                )

                if (
                    summary_response.status_code
                    == 200
                ):
                    summary_data = (
                        summary_response.json()
                    )

                    st.write(
                        "**Summary:**"
                    )

                    st.write(
                        summary_data[
                            "summary"
                        ]
                    )

                else:
                    st.error(
                        f"Summary failed: "
                        f"{summary_response.status_code} "
                        f"{summary_response.text}"
                    )

                st.write(
                    "**Original Listing Remarks:**"
                )

                st.write(
                    remark
                )

                if "score" in result:
                    st.write(
                        f"Similarity score: "
                        f"{result['score']:.3f}"
                    )

                st.divider()

        # ------------------------------------------
        # Keyword Search
        # ------------------------------------------

        with right_col:
            st.subheader(
                "Keyword Search Comparison"
            )

            keyword_results = (
                listings_df.copy()
            )

            filters = parse_data[
                "filters"
            ]

            if "city" in filters:
                keyword_results = (
                    keyword_results[
                        keyword_results[
                            "L_City"
                        ]
                        .fillna("")
                        .str.lower()
                        == filters[
                            "city"
                        ].lower()
                    ]
                )

            if "bedrooms" in filters:
                keyword_results = (
                    keyword_results[
                        keyword_results[
                            "beds"
                        ]
                        == filters[
                            "bedrooms"
                        ]
                    ]
                )

            if "amenities" in filters:
                for amenity in (
                    filters["amenities"]
                ):
                    keyword_results = (
                        keyword_results[
                            keyword_results[
                                "remarks"
                            ]
                            .fillna("")
                            .str.lower()
                            .str.contains(
                                amenity.lower(),
                                regex=False
                            )
                        ]
                    )

            keyword_results = (
                keyword_results.head(5)
            )

            if keyword_results.empty:
                st.write(
                    "No keyword-only results found."
                )

            else:
                for i, (_, row) in enumerate(
                    keyword_results.iterrows(),
                    start=1
                ):
                    st.markdown(
                        f"### Keyword Result {i}"
                    )

                    st.write(
                        row["remarks"]
                    )

                    st.divider()

    else:
        st.error(
            "Search request failed."
        )


# ------------------------------------------
# User Satisfaction Proxy
# ------------------------------------------

if st.session_state.has_searched:
    st.subheader(
        "Was this search helpful?"
    )

    feedback_col1, feedback_col2 = (
        st.columns(2)
    )

    with feedback_col1:
        if st.button(
            "👍 Helpful"
        ):
            st.session_state.satisfaction = (
                "Helpful"
            )

            st.success(
                "Thanks for your feedback!"
            )

    with feedback_col2:
        if st.button(
            "👎 Not Helpful"
        ):
            st.session_state.satisfaction = (
                "Not Helpful"
            )

            st.info(
                "Thanks for your feedback!"
            )


# ------------------------------------------
# Metrics Dashboard
# ------------------------------------------

st.sidebar.header(
    "Metrics"
)

st.sidebar.metric(
    "Query Volume",
    st.session_state.query_count
)

if st.session_state.satisfaction:
    st.sidebar.metric(
        "User Satisfaction",
        st.session_state.satisfaction
    )

else:
    st.sidebar.metric(
        "User Satisfaction",
        "No feedback yet"
    )

if st.session_state.latencies:
    average_latency = (
        sum(
            st.session_state.latencies
        )
        / len(
            st.session_state.latencies
        )
    )

    st.sidebar.metric(
        "Average Latency",
        f"{average_latency:.2f} sec"
    )

else:
    st.sidebar.metric(
        "Average Latency",
        "0.00 sec"
    )