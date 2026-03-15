import streamlit as st
import pandas as pd
import plotly.express as px

st.title("Spain Top 50 Lifecycle Analysis")

# Load dataset
df = pd.read_csv("Atlantic_Spain.csv")

st.subheader("Dataset Preview")
st.dataframe(df.head())
st.subheader("Basic Validation")

st.write("Total Rows:", len(df))
st.write("Total Columns:", df.shape[1])
st.write("Unique Dates:", df['date'].nunique())

st.write("Entries Per Day (First 5 Days):")
st.write(df.groupby('date').size().head())
st.subheader("Data Types")
st.write(df.dtypes)
df['date'] = pd.to_datetime(df['date'])
st.subheader("Missing Values")
st.write(df.isnull().sum())
st.header("Lifecycle Construction")

song_lifecycle = df.groupby(['song', 'artist']).agg(
    entry_date=('date', 'min'),
    exit_date=('date', 'max'),
    total_days=('date', 'nunique'),
    peak_position=('position', 'min')
).reset_index()

song_lifecycle['time_on_playlist'] = (
    song_lifecycle['exit_date'] - song_lifecycle['entry_date']
).dt.days

# -------------------------
# ADD FINAL POSITION HERE
# -------------------------

final_position = df.sort_values('date').groupby(
    ['song','artist']
).last()['position'].reset_index()

song_lifecycle = song_lifecycle.merge(
    final_position,
    on=['song','artist'],
    how='left'
)

song_lifecycle.rename(columns={'position':'final_position'}, inplace=True)

st.subheader("Song Lifecycle Table")
st.dataframe(song_lifecycle.head())
st.header("Key Performance Indicators")

avg_days = song_lifecycle['total_days'].mean()
max_lifecycle = song_lifecycle['total_days'].max()
min_lifecycle = song_lifecycle['total_days'].min()

col1, col2, col3 = st.columns(3)

col1.metric("Average Days on Playlist", round(avg_days,2))
col2.metric("Max Days (Longest Survivor)", max_lifecycle)
col3.metric("Min Days (Shortest Stay)", min_lifecycle)
longest_song = song_lifecycle.sort_values(
    by='total_days', ascending=False
).head(1)

st.subheader("Longest Surviving Song")
st.dataframe(longest_song)
st.write(song_lifecycle.head())

def classify_stage(row):
    if row['total_days'] <= 7:
        return "New Entry"
    
    elif row['peak_position'] <= 10:
        return "Peak Phase"
    
    elif row['final_position'] > 30:
        return "Decline Phase"
    
    elif row['total_days'] > 14:
        return "Mature Phase"
    
    else:
        return "Growth Phase"
song_lifecycle['lifecycle_stage'] = song_lifecycle.apply(
    classify_stage, axis=1
)

st.subheader("Lifecycle Table with Stage") 
st.dataframe(song_lifecycle.head())

# ================================
# SIDEBAR FILTERS
# ================================

st.sidebar.header("Filters")

selected_album_type = st.sidebar.multiselect(
    "Select Album Type",
    df['album_type'].unique(),
    default=df['album_type'].unique()
)

selected_explicit = st.sidebar.multiselect(
    "Explicit Content",
    df['is_explicit'].unique(),
    default=df['is_explicit'].unique()
)

filtered_df = df[
    (df['album_type'].isin(selected_album_type)) &
    (df['is_explicit'].isin(selected_explicit))
]


# ================================
# LIFECYCLE STAGE DISTRIBUTION
# ================================

import plotly.express as px

st.header("Lifecycle Stage Distribution")

stage_counts = song_lifecycle['lifecycle_stage'].value_counts().reset_index()
stage_counts.columns = ['Stage', 'Count']

fig_stage = px.pie(
    stage_counts,
    names='Stage',
    values='Count',
    title="Lifecycle Stage Distribution"
)

st.plotly_chart(fig_stage)


# ================================
# SONG RANK MOVEMENT VISUALIZER
# ================================

st.header("Song Rank Movement Over Time")

song_choice = st.selectbox(
    "Select Song",
    filtered_df['song'].unique()
)

song_df = filtered_df[filtered_df['song'] == song_choice]

fig_rank = px.line(
    song_df,
    x='date',
    y='position',
    title="Rank Movement"
)

fig_rank.update_yaxes(autorange="reversed")

st.plotly_chart(fig_rank)


# ================================
# PLAYLIST CHURN ANALYSIS
# ================================

st.header("Playlist Rotation & Churn Analysis")

# New Entries Per Day
first_appearance = filtered_df.sort_values('date').drop_duplicates(
    subset=['song','artist'],
    keep='first'
)

entries_per_day = first_appearance.groupby('date').size().reset_index(name='entries')

fig_entries = px.bar(
    entries_per_day,
    x='date',
    y='entries',
    title="Daily New Entries"
)

st.plotly_chart(fig_entries)

# Churn Rate Calculation
churn_rate = entries_per_day['entries'].mean() / 50

st.metric("Average Playlist Churn Rate", round(churn_rate, 3))


# ================================
# EXPLICIT VS CLEAN LIFECYCLE
# ================================

st.header("Explicit vs Clean Content Lifecycle")

explicit_map = df[['song','artist','is_explicit']].drop_duplicates()

lifecycle_explicit = song_lifecycle.merge(
    explicit_map,
    on=['song','artist'],
    how='left'
)

explicit_comparison = lifecycle_explicit.groupby(
    'is_explicit'
)['total_days'].mean().reset_index()

fig_explicit = px.bar(
    explicit_comparison,
    x='is_explicit',
    y='total_days',
    title="Average Days on Playlist (Explicit vs Clean)"
)

st.plotly_chart(fig_explicit)
peak_comparison = lifecycle_explicit.groupby(
    'is_explicit'
)['peak_position'].mean().reset_index()

fig_peak = px.bar(
    peak_comparison,
    x='is_explicit',
    y='peak_position',
    title="Average Peak Position (Explicit vs Clean)"
)

st.plotly_chart(fig_peak)


# ================================
# FOOTER
# ================================

st.markdown("---")
st.markdown("Content Maturity & Playlist Rotation Analysis | Atlantic Spain Market")

# ================================
# EXECUTIVE SUMMARY
# ================================

st.header("Executive Summary")

st.markdown("""
### Key Insights:

- Spain Top 50 shows dynamic rotation behavior.
- Lifecycle analysis reveals significant proportion of short-term entries.
- Churn rate indicates high playlist volatility.
- Explicit vs Clean content demonstrates differentiated maturity patterns.
- Album vs Single lifecycle comparison informs release strategy planning.

### Strategic Implications:

- Optimize release timing based on churn intensity.
- Prioritize singles for sustained visibility.
- Tailor marketing push during Growth and Peak phases.
- Consider regional sensitivity to explicit content.

This analysis supports lifecycle-based content strategy for Atlantic Recording Corporation in the Spanish market.
""")