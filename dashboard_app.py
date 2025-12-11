import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sqlite3
from datetime import datetime, timedelta

# Инициализация Dash app
app = dash.Dash(__name__)
app.title = "Space Weather Dashboard"

# Функция для загрузки данных
def load_data():
    conn = sqlite3.connect("data/space_weather.db")
    
    sunspots_df = pd.read_sql("SELECT * FROM solar_regions", conn)
    probabilities_df = pd.read_sql("SELECT * FROM flare_probabilities", conn)
    flux_df = pd.read_sql("SELECT * FROM solar_flux", conn)
    
    conn.close()
    
    # Преобразуем даты если нужно
    for df in [sunspots_df, probabilities_df, flux_df]:
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        if 'time_tag' in df.columns:
            df['time_tag'] = pd.to_datetime(df['time_tag'])
    
    return sunspots_df, probabilities_df, flux_df

# Загружаем данные
sunspots_df, probabilities_df, flux_df = load_data()

# Создаем layout
app.layout = html.Div([
    html.H1("🌞 Space Weather Dashboard", 
            style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': 30}),
    
    # Статистика сверху
    html.Div([
        html.Div([
            html.H3(f"{len(sunspots_df)}", style={'color': '#e74c3c', 'margin': 0}),
            html.P("Solar Regions", style={'margin': 0})
        ], className="stat-box"),
        
        html.Div([
            html.H3(f"{len(probabilities_df)}", style={'color': '#3498db', 'margin': 0}),
            html.P("Probability Records", style={'margin': 0})
        ], className="stat-box"),
        
        html.Div([
            html.H3(f"{len(flux_df)}", style={'color': '#2ecc71', 'margin': 0}),
            html.P("Flux Records", style={'margin': 0})
        ], className="stat-box"),
        
        html.Div([
            html.H3(f"{sunspots_df['spots_count'].sum() if not sunspots_df.empty else 0}", 
                   style={'color': '#f39c12', 'margin': 0}),
            html.P("Total Spots", style={'margin': 0})
        ], className="stat-box"),
    ], style={'display': 'flex', 'justifyContent': 'space-around', 'marginBottom': 30}),
    
    # Первая строка графиков
    html.Div([
        html.Div([
            html.H3("Solar Spots Distribution", style={'textAlign': 'center'}),
            dcc.Graph(id='sunspot-map')
        ], style={'width': '48%', 'display': 'inline-block'}),
        
        html.Div([
            html.H3("Flare Probabilities", style={'textAlign': 'center'}),
            dcc.Graph(id='flare-probabilities')
        ], style={'width': '48%', 'display': 'inline-block', 'marginLeft': '4%'}),
    ]),
    
    # Вторая строка графиков
    html.Div([
        html.Div([
            html.H3("Spot Classes Distribution", style={'textAlign': 'center'}),
            dcc.Graph(id='spot-classes')
        ], style={'width': '48%', 'display': 'inline-block'}),
        
        html.Div([
            html.H3("Solar Radio Flux", style={'textAlign': 'center'}),
            dcc.Graph(id='solar-flux')
        ], style={'width': '48%', 'display': 'inline-block', 'marginLeft': '4%'}),
    ], style={'marginTop': 30}),
    
    # Третья строка графиков
    html.Div([
        html.Div([
            html.H3("Area vs Spots Count", style={'textAlign': 'center'}),
            dcc.Graph(id='area-vs-spots')
        ], style={'width': '48%', 'display': 'inline-block'}),
        
        html.Div([
            html.H3("Magnetic Classes", style={'textAlign': 'center'}),
            dcc.Graph(id='magnetic-classes')
        ], style={'width': '48%', 'display': 'inline-block', 'marginLeft': '4%'}),
    ], style={'marginTop': 30}),
    
    # Кнопка обновления
    html.Div([
        html.Button('🔄 Refresh Data', id='refresh-button', n_clicks=0,
                   style={'padding': '10px 20px', 'fontSize': '16px', 'marginTop': '30px'})
    ], style={'textAlign': 'center'}),
    
    # Интервал для авто-обновления (опционально)
    dcc.Interval(
        id='interval-component',
        interval=60*1000,  # 1 минута
        n_intervals=0
    )
], style={'padding': '20px', 'fontFamily': 'Arial, sans-serif'})

# Callbacks для обновления графиков
@app.callback(
    [Output('sunspot-map', 'figure'),
     Output('flare-probabilities', 'figure'),
     Output('spot-classes', 'figure'),
     Output('solar-flux', 'figure'),
     Output('area-vs-spots', 'figure'),
     Output('magnetic-classes', 'figure')],
    [Input('refresh-button', 'n_clicks'),
     Input('interval-component', 'n_intervals')]
)
def update_graphs(n_clicks, n_intervals):
    # Перезагружаем данные при обновлении
    sunspots_df, probabilities_df, flux_df = load_data()
    
    # 1. Карта солнечных пятен
    sunspot_fig = create_sunspot_map(sunspots_df)
    
    # 2. Вероятности вспышек
    flare_prob_fig = create_flare_probabilities(probabilities_df)
    
    # 3. Классы пятен
    spot_classes_fig = create_spot_classes(sunspots_df)
    
    # 4. Солнечный поток
    solar_flux_fig = create_solar_flux(flux_df)
    
    # 5. Area vs Spots
    area_vs_spots_fig = create_area_vs_spots(sunspots_df)
    
    # 6. Магнитные классы
    magnetic_classes_fig = create_magnetic_classes(sunspots_df)
    
    return (sunspot_fig, flare_prob_fig, spot_classes_fig, 
            solar_flux_fig, area_vs_spots_fig, magnetic_classes_fig)

# Функции для создания графиков
def create_sunspot_map(df):
    if df.empty:
        return go.Figure().add_annotation(text="No data available", showarrow=False)
    
    # Берем последние 100 записей
    df_sample = df.tail(100).copy()
    
    fig = px.scatter(
        df_sample,
        x='longitude',
        y='latitude',
        size='area',
        color='spots_count',
        hover_name='region_number',
        hover_data=['spot_class', 'magnetic_class', 'area'],
        title='',
        color_continuous_scale='Viridis'
    )
    
    fig.update_layout(
        height=400,
        xaxis_title="Longitude",
        yaxis_title="Latitude",
        showlegend=False
    )
    
    return fig

def create_flare_probabilities(df):
    if df.empty or 'date' not in df.columns:
        return go.Figure().add_annotation(text="No data available", showarrow=False)
    
    df = df.sort_values('date')
    
    fig = go.Figure()
    
    if 'c_flare_1d' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['date'], y=df['c_flare_1d'],
            name='C-class',
            line=dict(color='blue', width=2)
        ))
    
    if 'm_flare_1d' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['date'], y=df['m_flare_1d'],
            name='M-class', 
            line=dict(color='orange', width=2)
        ))
    
    if 'x_flare_1d' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['date'], y=df['x_flare_1d'],
            name='X-class',
            line=dict(color='red', width=2)
        ))
    
    fig.update_layout(
        height=400,
        xaxis_title="Date",
        yaxis_title="Probability",
        showlegend=True
    )
    
    return fig

def create_spot_classes(df):
    if df.empty or 'spot_class' not in df.columns:
        return go.Figure().add_annotation(text="No data available", showarrow=False)
    
    spot_classes = df['spot_class'].value_counts().head(10)
    
    fig = px.bar(
        x=spot_classes.index,
        y=spot_classes.values,
        title='',
        labels={'x': 'Spot Class', 'y': 'Count'},
        color=spot_classes.values,
        color_continuous_scale='Viridis'
    )
    
    fig.update_layout(
        height=400,
        showlegend=False
    )
    
    return fig

def create_solar_flux(df):
    if df.empty or 'time_tag' not in df.columns:
        return go.Figure().add_annotation(text="No data available", showarrow=False)
    
    df = df.sort_values('time_tag')
    
    fig = go.Figure()
    
    if 'flux' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['time_tag'], y=df['flux'],
            name='Solar Flux',
            line=dict(color='green', width=2),
            fill='tozeroy',
            fillcolor='rgba(0,255,0,0.1)'
        ))
    
    fig.update_layout(
        height=400,
        xaxis_title="Date",
        yaxis_title="Flux (sfu)",
        showlegend=False
    )
    
    return fig

def create_area_vs_spots(df):
    if df.empty or 'area' not in df.columns or 'spots_count' not in df.columns:
        return go.Figure().add_annotation(text="No data available", showarrow=False)
    
    fig = px.scatter(
        df, 
        x='area', 
        y='spots_count',
        title='',
        labels={'area': 'Area', 'spots_count': 'Number of Spots'},
        opacity=0.6,
        color='c_flare_prob',
        color_continuous_scale='Viridis'
    )
    
    fig.update_layout(
        height=400,
        showlegend=False
    )
    
    return fig

def create_magnetic_classes(df):
    if df.empty or 'magnetic_class' not in df.columns:
        return go.Figure().add_annotation(text="No data available", showarrow=False)
    
    magnetic_classes = df['magnetic_class'].value_counts().head(8)
    
    fig = px.pie(
        values=magnetic_classes.values,
        names=magnetic_classes.index,
        title=''
    )
    
    fig.update_layout(
        height=400,
        showlegend=True
    )
    
    return fig

# CSS стили
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            .stat-box {
                background: white;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                text-align: center;
                min-width: 150px;
            }
            body {
                background-color: #f8f9fa;
                margin: 0;
                padding: 0;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

if __name__ == '__main__':
    print("🚀 Starting Space Weather Dashboard...")
    print("📊 Open http://localhost:8050 in your browser")
    app.run(debug=True, host='127.0.0.1', port=8050)