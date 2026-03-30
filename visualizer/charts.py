import requests
import plotly.graph_objects as go
import plotly.express as px
from collections import Counter
import pandas as pd

# ─────────────────────────────────────────
# Step 1: Fetch Side Effects Data from OpenFDA
# ─────────────────────────────────────────
def get_side_effects(drug_name):
    print(f"🔍 Searching side effects for '{drug_name}'...")
    
    url = f"https://api.fda.gov/drug/event.json?search=patient.drug.medicinalproduct:{drug_name}&count=patient.reaction.reactionmeddrapt.exact&limit=10"
    
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        
        results = data.get('results', [])
        
        if not results:
            return None
            
        # Extract side effects and their frequency
        side_effects = []
        for item in results:
            side_effects.append({
                "effect": item['term'].title(),
                "count": item['count']
            })
        
        return side_effects
    
    except:
        return None

# ─────────────────────────────────────────
# Step 2: Create Bar Chart
# ─────────────────────────────────────────
def plot_bar_chart(drug_name, side_effects):
    effects = [item['effect'] for item in side_effects]
    counts  = [item['count']  for item in side_effects]
    
    fig = go.Figure(go.Bar(
        x=counts,
        y=effects,
        orientation='h',  # Horizontal bar
        marker_color='crimson'
    ))
    
    fig.update_layout(
        title=f"💊 {drug_name.upper()} — Top Side Effects",
        xaxis_title="Reported Cases",
        yaxis_title="Side Effect",
        height=500,
        template="plotly_white"
    )
    
    fig.show()
    print(f"✅ Bar chart ready!")

# ─────────────────────────────────────────
# Step 3: Create Pie Chart
# ─────────────────────────────────────────
def plot_pie_chart(drug_name, side_effects):
    effects = [item['effect'] for item in side_effects]
    counts  = [item['count']  for item in side_effects]
    
    fig = px.pie(
        names=effects,
        values=counts,
        title=f"💊 {drug_name.upper()} — Side Effects Distribution",
        color_discrete_sequence=px.colors.sequential.RdBu
    )
    
    fig.show()
    print(f"✅ Pie chart ready!")

# ─────────────────────────────────────────
# Step 4: Main Function
# ─────────────────────────────────────────
def visualize_side_effects(drug_name):
    side_effects = get_side_effects(drug_name)
    
    if not side_effects:
        print(f"❌ No side effects found for '{drug_name}'!")
        return
    
    print(f"\n📊 Top side effects for '{drug_name}':")
    for item in side_effects:
        print(f"   {item['effect']}: {item['count']} cases")
    
    print("\n📊 Generating charts...")
    plot_bar_chart(drug_name, side_effects)
    plot_pie_chart(drug_name, side_effects)

# ─────────────────────────────────────────
# Test
# ─────────────────────────────────────────
if __name__ == "__main__":
    drug_name = input("Enter medicine name: ")
    visualize_side_effects(drug_name)