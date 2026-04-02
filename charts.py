
from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st


def render_schedule_chart(schedule_df: pd.DataFrame) -> None:
    if schedule_df.empty:
        st.info('No schedule data available for charting.')
        return

    df = schedule_df.copy()
    if 'away' not in df.columns or 'home' not in df.columns:
        return

    df['matchup'] = df['away'].astype(str) + ' at ' + df['home'].astype(str)

    away_col = 'away_score' if 'away_score' in df.columns else None
    home_col = 'home_score' if 'home_score' in df.columns else None

    if away_col and home_col:
        fig = px.bar(
            df,
            x='matchup',
            y=[away_col, home_col],
            barmode='group',
            title='Selected Date Score Snapshot',
        )
    else:
        fig = px.bar(
            df,
            x='matchup',
            title='Selected Date Schedule',
        )

    fig.update_layout(height=340, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig, use_container_width=True)


def render_month_schedule_chart(schedule_df: pd.DataFrame, team_id: int) -> None:
    if schedule_df.empty:
        return

    df = schedule_df.copy()
    if 'officialDate' not in df.columns:
        return

    df['officialDate'] = pd.to_datetime(df['officialDate'], errors='coerce')

    if 'home_id' in df.columns and 'away_score' in df.columns and 'home_score' in df.columns:
        df['Team Runs'] = df.apply(
            lambda r: r['home_score'] if int(r.get('home_id', 0)) == int(team_id) else r['away_score'],
            axis=1,
        )
        df['Opp Runs'] = df.apply(
            lambda r: r['away_score'] if int(r.get('home_id', 0)) == int(team_id) else r['home_score'],
            axis=1,
        )

        fig = px.bar(
            df,
            x='officialDate',
            y=['Team Runs', 'Opp Runs'],
            barmode='group',
            title='Current Month Results',
        )
        fig.update_layout(height=360, margin=dict(l=20, r=20, t=50, b=20))
        st.plotly_chart(fig, use_container_width=True)


def render_recent_trend_chart(recent_games_df: pd.DataFrame) -> None:
    if recent_games_df.empty:
        st.info('No completed recent games are available yet.')
        return

    needed = {'Date', 'Team Runs', 'Opp Runs'}
    if not needed.issubset(recent_games_df.columns):
        return

    fig = px.line(
        recent_games_df,
        x='Date',
        y=['Team Runs', 'Opp Runs'],
        markers=True,
        title='Recent Runs Trend',
    )
    fig.update_layout(height=380, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig, use_container_width=True)


def render_run_diff_chart(recent_games_df: pd.DataFrame) -> None:
    if recent_games_df.empty:
        return

    needed = {'Date', 'Run Diff'}
    if not needed.issubset(recent_games_df.columns):
        return

    color_col = 'Result' if 'Result' in recent_games_df.columns else None

    fig = px.bar(
        recent_games_df,
        x='Date',
        y='Run Diff',
        color=color_col,
        title='Recent Game Run Differential',
    )
    fig.update_layout(height=340, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig, use_container_width=True)


def render_rolling_chart(rolling_df: pd.DataFrame) -> None:
    if rolling_df.empty:
        st.info('Not enough completed games for rolling trend lines yet.')
        return

    candidates = ['Runs 3', 'Runs 5', 'Diff 3', 'Diff 5']
    y_cols = [c for c in candidates if c in rolling_df.columns]
    if not y_cols:
        return

    x_col = 'Date' if 'Date' in rolling_df.columns else rolling_df.columns[0]

    fig = px.line(
        rolling_df,
        x=x_col,
        y=y_cols,
        markers=True,
        title='Rolling Team Trend Lines',
    )
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig, use_container_width=True)


def render_pitch_mix_chart(pitch_mix_df: pd.DataFrame) -> None:
    if pitch_mix_df.empty:
        st.info('Pitch-mix data is not available yet.')
        return

    if 'Pitch Type' not in pitch_mix_df.columns:
        return

    if 'Usage %' in pitch_mix_df.columns:
        y_col = 'Usage %'
    else:
        possible = [c for c in pitch_mix_df.columns if c != 'Pitch Type']
        if not possible:
            return
        y_col = possible[0]

    color_col = 'Success' if 'Success' in pitch_mix_df.columns else None

    fig = px.bar(
        pitch_mix_df,
        x='Pitch Type',
        y=y_col,
        color=color_col,
        title='Pitch Type Usage',
    )
    fig.update_layout(height=360, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig, use_container_width=True)


def render_statcast_scatter(batter_df: pd.DataFrame) -> None:
    if batter_df.empty:
        st.info('Exit velocity data is not available yet.')
        return

    needed = {'Avg EV', 'Hard Hit %', 'BIP', 'Batter'}
    if not needed.issubset(batter_df.columns):
        return

    color_col = 'Grade' if 'Grade' in batter_df.columns else None

    fig = px.scatter(
        batter_df,
        x='Avg EV',
        y='Hard Hit %',
        size='BIP',
        color=color_col,
        hover_name='Batter',
        title='Batter Quality of Contact',
    )
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig, use_container_width=True)


def render_hot_zone_chart(zone_df: pd.DataFrame, title: str = 'Hot Zone') -> None:
    if zone_df.empty:
        st.info('No hot-zone data is available yet.')
        return

    needed = {'hit_coordinate_x', 'hit_coordinate_y'}
    if not needed.issubset(zone_df.columns):
        st.info('Hot-zone coordinates are unavailable.')
        return

    df = zone_df.dropna(subset=['hit_coordinate_x', 'hit_coordinate_y']).copy()
    if df.empty:
        st.info('Hot-zone coordinates are unavailable.')
        return

    fig = px.density_heatmap(
        df,
        x='hit_coordinate_x',
        y='hit_coordinate_y',
        nbinsx=18,
        nbinsy=18,
        color_continuous_scale='YlOrRd',
        title=title,
    )
    fig.update_layout(
        height=420,
        margin=dict(l=20, r=20, t=50, b=20),
        xaxis_title='Field X',
        yaxis_title='Field Y',
    )
    st.plotly_chart(fig, use_container_width=True)


def render_pitching_trend_heatmap(zone_df: pd.DataFrame, title: str = 'Pitching Trend Heat Map') -> None:
    if zone_df.empty:
        st.info('No pitch-location heat map is available yet.')
        return

    needed = {'plate_x', 'plate_z'}
    if not needed.issubset(zone_df.columns):
        st.info('Pitch-location coordinates are unavailable.')
        return

    df = zone_df.dropna(subset=['plate_x', 'plate_z']).copy()
    if df.empty:
        st.info('Pitch-location coordinates are unavailable.')
        return

    fig = px.density_heatmap(
        df,
        x='plate_x',
        y='plate_z',
        nbinsx=16,
        nbinsy=14,
        color_continuous_scale='Blues',
        title=title,
    )
    fig.update_layout(
        height=420,
        margin=dict(l=20, r=20, t=50, b=20),
        xaxis_title='Plate X',
        yaxis_title='Plate Z',
    )
    st.plotly_chart(fig, use_container_width=True)
