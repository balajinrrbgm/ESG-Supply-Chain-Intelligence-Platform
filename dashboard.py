"""
ESG Supply Chain Intelligence Dashboard
Real-time ESG monitoring and compliance tracking dashboard built with Flask and Plotly
"""

import os
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from flask import Flask, render_template, jsonify, request
from google.cloud import bigquery
from google.cloud import aiplatform
from datetime import datetime, timedelta
import logging

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key')

class ESGDashboard:
    """
    Main dashboard class for ESG Supply Chain Intelligence
    """

    def __init__(self, project_id: str):
        self.project_id = project_id
        self.bq_client = bigquery.Client(project=project_id)
        self.logger = logging.getLogger(__name__)

    def get_esg_overview_data(self) -> dict:
        """Get overview statistics for the dashboard"""

        query = f"""
        WITH current_stats AS (
          SELECT 
            COUNT(*) as total_suppliers,
            AVG(esg_score) as avg_esg_score,
            SUM(carbon_footprint) as total_carbon_footprint,
            COUNT(CASE WHEN compliance_status = 'NON_COMPLIANT' THEN 1 END) as non_compliant_count,
            COUNT(CASE WHEN risk_level = 'HIGH_RISK' THEN 1 END) as high_risk_count
          FROM `{self.project_id}.esg_supply_chain_data.supply_chain_data`
          WHERE DATE(extracted_at) = CURRENT_DATE()
        )
        SELECT * FROM current_stats
        """

        result = list(self.bq_client.query(query))
        if result:
            row = result[0]
            return {
                'total_suppliers': row.total_suppliers,
                'avg_esg_score': round(row.avg_esg_score or 0, 2),
                'total_carbon_footprint': round(row.total_carbon_footprint or 0, 2),
                'non_compliant_count': row.non_compliant_count,
                'high_risk_count': row.high_risk_count,
                'compliance_rate': round((row.total_suppliers - row.non_compliant_count) / row.total_suppliers * 100, 2) if row.total_suppliers else 0
            }
        return {}

    def get_esg_trends_data(self, days: int = 30) -> pd.DataFrame:
        """Get ESG trends over time"""

        query = f"""
        SELECT 
          DATE(extracted_at) as date,
          AVG(esg_score) as avg_esg_score,
          AVG(environmental_score) as avg_env_score,
          AVG(social_score) as avg_social_score,
          AVG(governance_score) as avg_gov_score,
          SUM(carbon_footprint) as daily_carbon_footprint
        FROM `{self.project_id}.esg_supply_chain_data.supply_chain_data` sc
        LEFT JOIN `{self.project_id}.esg_supply_chain_data.esg_ratings` er
          ON sc.supplier_name = er.company_name
        WHERE DATE(sc.extracted_at) >= DATE_SUB(CURRENT_DATE(), INTERVAL {days} DAY)
        GROUP BY DATE(extracted_at)
        ORDER BY date
        """

        return self.bq_client.query(query).to_dataframe()

    def get_supplier_risk_distribution(self) -> pd.DataFrame:
        """Get supplier risk level distribution"""

        query = f"""
        SELECT 
          risk_level,
          COUNT(*) as count,
          AVG(esg_score) as avg_score
        FROM `{self.project_id}.esg_supply_chain_data.supply_chain_data`
        WHERE DATE(extracted_at) = CURRENT_DATE()
        GROUP BY risk_level
        ORDER BY avg_score DESC
        """

        return self.bq_client.query(query).to_dataframe()

    def get_industry_esg_performance(self) -> pd.DataFrame:
        """Get ESG performance by industry sector"""

        query = f"""
        SELECT 
          industry_sector,
          COUNT(*) as supplier_count,
          AVG(esg_score) as avg_esg_score,
          SUM(carbon_footprint) as total_carbon,
          COUNT(CASE WHEN compliance_status = 'NON_COMPLIANT' THEN 1 END) as non_compliant
        FROM `{self.project_id}.esg_supply_chain_data.supply_chain_data`
        WHERE DATE(extracted_at) = CURRENT_DATE()
          AND industry_sector IS NOT NULL
        GROUP BY industry_sector
        HAVING supplier_count >= 5  -- Only show industries with sufficient data
        ORDER BY avg_esg_score DESC
        """

        return self.bq_client.query(query).to_dataframe()

    def get_compliance_alerts(self) -> pd.DataFrame:
        """Get recent compliance alerts and violations"""

        query = f"""
        SELECT 
          supplier_name,
          risk_level,
          compliance_status,
          esg_score,
          carbon_footprint,
          country,
          industry_sector,
          extracted_at
        FROM `{self.project_id}.esg_supply_chain_data.supply_chain_data`
        WHERE (
          compliance_status = 'NON_COMPLIANT' 
          OR risk_level = 'HIGH_RISK'
          OR esg_score < 40
        )
        AND DATE(extracted_at) >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
        ORDER BY extracted_at DESC
        LIMIT 50
        """

        return self.bq_client.query(query).to_dataframe()

# Initialize dashboard
dashboard = ESGDashboard(os.getenv('GOOGLE_CLOUD_PROJECT_ID', 'your-project-id'))

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/overview')
def api_overview():
    """API endpoint for overview statistics"""
    try:
        data = dashboard.get_esg_overview_data()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/esg_trends')
def api_esg_trends():
    """API endpoint for ESG trends chart"""
    try:
        days = request.args.get('days', 30, type=int)
        df = dashboard.get_esg_trends_data(days)

        # Create Plotly chart
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['avg_esg_score'],
            mode='lines+markers',
            name='Overall ESG Score',
            line=dict(color='#1f77b4', width=3)
        ))

        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['avg_env_score'],
            mode='lines',
            name='Environmental Score',
            line=dict(color='#2ca02c')
        ))

        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['avg_social_score'],
            mode='lines',
            name='Social Score',
            line=dict(color='#ff7f0e')
        ))

        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['avg_gov_score'],
            mode='lines',
            name='Governance Score',
            line=dict(color='#d62728')
        ))

        fig.update_layout(
            title='ESG Score Trends Over Time',
            xaxis_title='Date',
            yaxis_title='ESG Score',
            hovermode='x unified',
            template='plotly_white'
        )

        return jsonify(fig.to_dict())

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/risk_distribution')
def api_risk_distribution():
    """API endpoint for risk distribution pie chart"""
    try:
        df = dashboard.get_supplier_risk_distribution()

        fig = px.pie(
            df,
            values='count',
            names='risk_level',
            title='Supplier Risk Level Distribution',
            color_discrete_map={
                'LOW_RISK': '#2ca02c',
                'MEDIUM_RISK': '#ff7f0e',
                'HIGH_RISK': '#d62728'
            }
        )

        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(template='plotly_white')

        return jsonify(fig.to_dict())

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/industry_performance')
def api_industry_performance():
    """API endpoint for industry ESG performance"""
    try:
        df = dashboard.get_industry_esg_performance()

        fig = px.bar(
            df,
            x='industry_sector',
            y='avg_esg_score',
            title='ESG Performance by Industry Sector',
            color='avg_esg_score',
            color_continuous_scale='RdYlGn'
        )

        fig.update_layout(
            xaxis_title='Industry Sector',
            yaxis_title='Average ESG Score',
            xaxis_tickangle=-45,
            template='plotly_white'
        )

        return jsonify(fig.to_dict())

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/compliance_alerts')
def api_compliance_alerts():
    """API endpoint for compliance alerts"""
    try:
        df = dashboard.get_compliance_alerts()

        # Convert to list of dictionaries for JSON serialization
        alerts = df.to_dict('records')

        # Format dates
        for alert in alerts:
            if 'extracted_at' in alert:
                alert['extracted_at'] = alert['extracted_at'].strftime('%Y-%m-%d %H:%M:%S')

        return jsonify(alerts)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/carbon_footprint_trends')
def api_carbon_trends():
    """API endpoint for carbon footprint trends"""
    try:
        df = dashboard.get_esg_trends_data(90)  # 3 months of data

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['daily_carbon_footprint'],
            mode='lines+markers',
            name='Daily Carbon Footprint',
            fill='tonexty',
            line=dict(color='#8B4513', width=2)
        ))

        fig.update_layout(
            title='Carbon Footprint Trends (Tons CO2 equivalent)',
            xaxis_title='Date',
            yaxis_title='Carbon Footprint (Tons CO2)',
            template='plotly_white'
        )

        return jsonify(fig.to_dict())

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv('DASHBOARD_PORT', 8080))
    host = os.getenv('DASHBOARD_HOST', '0.0.0.0')

    app.run(
        host=host,
        port=port,
        debug=True
    )
