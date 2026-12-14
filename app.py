
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns



# Page configuration

st.set_page_config(
    page_title="Netflix Data Explorer",
    page_icon="🎬",
    layout="wide"
)



# 2. HELPER FUNCTIONS


def get_multi_values(series):
    """Extract unique values from comma-separated columns."""

    values = (
        series.dropna()
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
    )

    return sorted(values[values != ""].unique().tolist())


def apply_multi_filter(data, column, selected_values):
    """Filter columns containing multiple comma-separated values."""

    if selected_values:
        return data[
            data[column].fillna("").apply(
                lambda value: any(
                    item.strip() in selected_values
                    for item in str(value).split(",")
                )
            )
        ]

    return data


#HEADER

st.title("🎬 Netflix Data Explorer")

st.write(
    "Explore, analyze and visualize datasets "
    "through an interactive dashboard."
)

st.divider()



#DATA SOURCE


st.sidebar.header("📂 Data Source")

source = st.sidebar.radio(
    "Choose data source:",
    ["Upload CSV", "Import from URL"]
)

if "df" not in st.session_state:
    st.session_state.df = None

if "dataset_name" not in st.session_state:
    st.session_state.dataset_name = None


if source == "Upload CSV":

    uploaded_file = st.sidebar.file_uploader(
        "Upload your CSV file",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:
            df = pd.read_csv(uploaded_file)

            st.session_state.df = df
            st.session_state.dataset_name = uploaded_file.name

            st.sidebar.success("Dataset uploaded successfully!")

        except Exception as e:
            st.sidebar.error(f"Error: {e}")


elif source == "Import from URL":

    url = st.sidebar.text_input(
        "Enter CSV URL",
        placeholder="https://example.com/data.csv"
    )

    if st.sidebar.button(
        "Load Dataset",
        use_container_width=True
    ):

        if not url.strip():
            st.sidebar.warning("Please enter a URL.")

        elif not url.startswith(("https://", "http://")):
            st.sidebar.error("Please enter a valid URL.")

        else:
            try:
                df = pd.read_csv(url)

                st.session_state.df = df
                st.session_state.dataset_name = "Imported from URL"

                st.sidebar.success("Dataset loaded successfully!")

            except Exception as e:
                st.sidebar.error(
                    f"Could not load dataset: {e}"
                )



#MAIN DASHBOARD

if st.session_state.df is not None:

    df = st.session_state.df.copy()

    st.sidebar.divider()
    st.sidebar.header("🎛️ Data Filters")

    filtered_df = df.copy()



    # FILTER 1: TYPE

    if "type" in df.columns:

        types = sorted(df["type"].dropna().unique())

        selected_types = st.sidebar.multiselect(
            "Content Type",
            types,
            default=types
        )

        if selected_types:
            filtered_df = filtered_df[
                filtered_df["type"].isin(selected_types)
            ]
        else:
            filtered_df = filtered_df.iloc[0:0]


   
    # FILTER 2: COUNTRY
   

    if "country" in df.columns:

        countries = get_multi_values(df["country"])

        selected_countries = st.sidebar.multiselect(
            "Country",
            countries
        )

        filtered_df = apply_multi_filter(
            filtered_df,
            "country",
            selected_countries
        )


   
    # FILTER 3: RELEASE YEAR
    

    if "release_year" in df.columns:

        years = pd.to_numeric(
            df["release_year"],
            errors="coerce"
        ).dropna()

        if not years.empty:

            min_year = int(years.min())
            max_year = int(years.max())

            if min_year < max_year:

                selected_years = st.sidebar.slider(
                    "Release Year",
                    min_value=min_year,
                    max_value=max_year,
                    value=(min_year, max_year)
                )

                year_values = pd.to_numeric(
                    filtered_df["release_year"],
                    errors="coerce"
                )

                filtered_df = filtered_df[
                    year_values.between(
                        selected_years[0],
                        selected_years[1]
                    )
                ]


   
    # FILTER 4: RATING
   

    if "rating" in df.columns:

        ratings = sorted(
            df["rating"].dropna().unique().tolist()
        )

        selected_ratings = st.sidebar.multiselect(
            "Rating",
            ratings,
            default=ratings
        )

        if selected_ratings:
            filtered_df = filtered_df[
                filtered_df["rating"].isin(selected_ratings)
            ]
        else:
            filtered_df = filtered_df.iloc[0:0]


    
    # FILTER 5: GENRE
    

    if "listed_in" in df.columns:

        genres = get_multi_values(df["listed_in"])

        selected_genres = st.sidebar.multiselect(
            "Genre",
            genres
        )

        filtered_df = apply_multi_filter(
            filtered_df,
            "listed_in",
            selected_genres
        )


  
    #DASHBOARD TABS
    

    tab1, tab2, tab3 = st.tabs(
        ["📊 Overview", "📈 Visualizations", "📋 Data Explorer"]
    )


   
    # TAB 1: OVERVIEW
    

    with tab1:

        st.subheader("Dataset Overview")

        st.caption(
            f"Dataset: {st.session_state.dataset_name}"
        )

        if filtered_df.empty:

            st.warning("No records match the selected filters.")

        else:

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric(
                    "Total Titles",
                    f"{len(filtered_df):,}"
                )

            with col2:

                if "type" in filtered_df.columns:

                    movies = (
                        filtered_df["type"] == "Movie"
                    ).sum()

                    st.metric("Movies", f"{movies:,}")

                else:
                    st.metric(
                        "Total Columns",
                        filtered_df.shape[1]
                    )

            with col3:

                if "type" in filtered_df.columns:

                    shows = (
                        filtered_df["type"] == "TV Show"
                    ).sum()

                    st.metric("TV Shows", f"{shows:,}")

                else:
                    st.metric(
                        "Missing Values",
                        int(filtered_df.isna().sum().sum())
                    )

            with col4:

                if "country" in filtered_df.columns:

                    total_countries = len(
                        get_multi_values(filtered_df["country"])
                    )

                    st.metric(
                        "Countries",
                        total_countries
                    )

                else:
                    st.metric(
                        "Numeric Columns",
                        len(
                            filtered_df.select_dtypes(
                                include="number"
                            ).columns
                        )
                    )

            st.divider()

            st.subheader("Content Distribution")

            if "type" in filtered_df.columns:

                fig, ax = plt.subplots(figsize=(8, 4))

                sns.countplot(
                    data=filtered_df,
                    x="type",
                    hue="type",
                    legend=False,
                    ax=ax
                )

                ax.set_title("Movies vs TV Shows")
                ax.set_xlabel("Content Type")
                ax.set_ylabel("Number of Titles")

                st.pyplot(fig)
                plt.close(fig)

            if "release_year" in filtered_df.columns:

                st.subheader("Content Releases Over the Years")

                release_counts = (
                    pd.to_numeric(
                        filtered_df["release_year"],
                        errors="coerce"
                    )
                    .dropna()
                    .value_counts()
                    .sort_index()
                )

                if not release_counts.empty:

                    fig, ax = plt.subplots(figsize=(12, 4))

                    sns.lineplot(
                        x=release_counts.index,
                        y=release_counts.values,
                        ax=ax
                    )

                    ax.set_title("Titles by Release Year")
                    ax.set_xlabel("Release Year")
                    ax.set_ylabel("Number of Titles")

                    st.pyplot(fig)
                    plt.close(fig)


  
    # TAB 2: VISUALIZATIONS
    

    with tab2:

        st.subheader("Data Visualizations")

        if filtered_df.empty:

            st.warning("No data available for visualization.")

        else:

            all_columns = filtered_df.columns.tolist()

            numeric_columns = (
                filtered_df.select_dtypes(
                    include="number"
                ).columns.tolist()
            )

            chart_type = st.selectbox(
                "Choose visualization type:",
                [
                    "Bar Chart",
                    "Line Chart",
                    "Scatterplot",
                    "Histogram",
                    "Boxplot",
                    "Pie Chart"
                ]
            )

            x_col = st.selectbox(
                "Select X-axis:",
                all_columns
            )

            y_col = None

            if chart_type in [
                "Bar Chart",
                "Line Chart",
                "Scatterplot"
            ]:

                if numeric_columns:

                    y_col = st.selectbox(
                        "Select Y-axis:",
                        numeric_columns
                    )

                else:

                    st.warning(
                        "This chart requires a numeric column."
                    )

            if st.button(
                "Generate Chart",
                use_container_width=True
            ):

                try:

                    fig, ax = plt.subplots(figsize=(10, 5))

                    # BAR CHART

                    if chart_type == "Bar Chart":

                        if y_col is not None:

                            chart_data = (
                                filtered_df.groupby(x_col)[y_col]
                                .mean()
                                .sort_values(ascending=False)
                                .head(15)
                            )

                            sns.barplot(
                                x=chart_data.index,
                                y=chart_data.values,
                                ax=ax
                            )

                            ax.set_ylabel(f"Average {y_col}")

                        else:

                            counts = (
                                filtered_df[x_col]
                                .fillna("Missing")
                                .value_counts()
                                .head(15)
                            )

                            sns.barplot(
                                x=counts.index,
                                y=counts.values,
                                ax=ax
                            )

                            ax.set_ylabel("Count")

                        ax.set_xlabel(x_col)
                        ax.tick_params(axis="x", rotation=45)


                    # LINE CHART

                    elif chart_type == "Line Chart":

                        if y_col is None:
                            plt.close(fig)
                            st.warning("Select a numeric Y-axis.")
                            st.stop()

                        sns.lineplot(
                            data=filtered_df,
                            x=x_col,
                            y=y_col,
                            ax=ax
                        )

                        ax.set_title(f"{y_col} by {x_col}")


                    # SCATTERPLOT

                    elif chart_type == "Scatterplot":

                        if (
                            y_col is None
                            or x_col not in numeric_columns
                        ):
                            plt.close(fig)
                            st.warning(
                                "Scatterplot requires numeric X and Y columns."
                            )
                            st.stop()

                        sns.scatterplot(
                            data=filtered_df,
                            x=x_col,
                            y=y_col,
                            ax=ax
                        )


                    # HISTOGRAM

                    elif chart_type == "Histogram":

                        if x_col not in numeric_columns:
                            plt.close(fig)
                            st.warning(
                                "Histogram requires a numeric column."
                            )
                            st.stop()

                        sns.histplot(
                            data=filtered_df,
                            x=x_col,
                            kde=True,
                            ax=ax
                        )


                    # BOXPLOT

                    elif chart_type == "Boxplot":

                        if x_col not in numeric_columns:
                            plt.close(fig)
                            st.warning(
                                "Boxplot requires a numeric column."
                            )
                            st.stop()

                        sns.boxplot(
                            data=filtered_df,
                            x=x_col,
                            ax=ax
                        )


                    # PIE CHART

                    elif chart_type == "Pie Chart":

                        counts = (
                            filtered_df[x_col]
                            .fillna("Missing")
                            .value_counts()
                            .head(10)
                        )

                        if counts.empty:
                            plt.close(fig)
                            st.warning("No data available for this chart.")
                            st.stop()

                        ax.pie(
                            counts.values,
                            labels=counts.index,
                            autopct="%1.1f%%",
                            startangle=90
                        )

                        ax.set_title(f"Distribution of {x_col}")


                    if chart_type != "Pie Chart":
                        ax.set_title(f"{chart_type}: {x_col}")

                    plt.tight_layout()

                    st.pyplot(fig)
                    plt.close(fig)

                except Exception as e:

                    st.error(f"Could not generate chart: {e}")


   
    # TAB 3: DATA EXPLORER
    

    with tab3:

        st.subheader("Data Explorer")

        if filtered_df.empty:

            st.warning("No records match the selected filters.")

        else:

            st.write(
                f"Showing {len(filtered_df):,} filtered records."
            )

            show_all = st.checkbox(
                "Show all filtered rows"
            )

            if show_all:

                st.dataframe(
                    filtered_df,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                number_of_rows = st.slider(
                    "Number of rows",
                    min_value=1,
                    max_value=min(100, len(filtered_df)),
                    value=min(10, len(filtered_df))
                )

                st.dataframe(
                    filtered_df.head(number_of_rows),
                    use_container_width=True,
                    hide_index=True
                )

            st.divider()

            st.subheader("Dataset Information")

            info_df = pd.DataFrame({
                "Column": filtered_df.columns,
                "Data Type": filtered_df.dtypes.astype(str).values,
                "Missing Values": filtered_df.isna().sum().values
            })

            st.dataframe(
                info_df,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.download_button(
                label="⬇️ Download Filtered Data as CSV",
                data=filtered_df.to_csv(index=False).encode("utf-8"),
                file_name="filtered_dataset.csv",
                mime="text/csv",
                use_container_width=True
            )



# WELCOME MESSAGE


else:

    st.info(
        "👈 Upload a CSV file or import a dataset using a URL "
        "to get started."
    )

    st.subheader("Welcome to Netflix Data Explorer")

    st.write(
        "Import your dataset, explore its structure, "
        "apply filters and create interactive visualizations."
    )
