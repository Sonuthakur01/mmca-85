import streamlit as st
import networkx as nx
import random
import matplotlib.pyplot as plt

# -----------------------------
# TITLE
# -----------------------------
st.title("📢 Corporate Product Campaign Spread")
st.write("Modeling product awareness & adoption using Influence Maximization and Network Effects")

# -----------------------------
# SIDEBAR INPUTS
# -----------------------------
st.sidebar.header("⚙️ Campaign Settings")

num_users = st.sidebar.slider("Audience Size", 50, 500, 150)
connection_prob = st.sidebar.slider("Network Connectivity", 0.01, 0.2, 0.05)
num_influencers = st.sidebar.slider("Seed Users (Influencers)", 1, 20, 8)
steps = st.sidebar.slider("Campaign Duration (Steps)", 5, 50, 20)
awareness_prob = st.sidebar.slider("Awareness Probability", 0.0, 1.0, 0.3)
adoption_prob = st.sidebar.slider("Adoption Probability", 0.0, 1.0, 0.2)

# -----------------------------
# MODEL FUNCTION
# -----------------------------
def campaign_model():
    # Create audience network
    G = nx.erdos_renyi_graph(num_users, connection_prob)
    
    # Influence Maximization (Degree Centrality)
    centrality = nx.degree_centrality(G)
    influencers = sorted(centrality, key=centrality.get, reverse=True)[:num_influencers]
    
    # States: 0=Unaware, 1=Aware, 2=Adopted
    state = {node: 0 for node in G.nodes()}
    
    # Seed users (initial adopters)
    for s in influencers:
        state[s] = 2
    
    awareness_history = []
    adoption_history = []
    
    # Simulation (Network Effect Spread)
    for step in range(steps):
        new_state = state.copy()
        
        for node in G.nodes():
            if state[node] == 0:
                neighbors = list(G.neighbors(node))
                adopted_neighbors = sum(1 for n in neighbors if state[n] == 2)
                
                # Awareness spreads through network
                prob = 1 - (1 - awareness_prob) ** adopted_neighbors
                if random.random() < prob:
                    new_state[node] = 1
                    
            elif state[node] == 1:
                # Adoption decision
                if random.random() < adoption_prob:
                    new_state[node] = 2
        
        state = new_state
        
        awareness_history.append(sum(1 for s in state.values() if s >= 1))
        adoption_history.append(sum(1 for s in state.values() if s == 2))
    
    return influencers, awareness_history, adoption_history, G, state

# -----------------------------
# RUN SIMULATION
# -----------------------------
if st.button("🚀 Run Campaign"):
    influencers, awareness, adoption, G, state = campaign_model()
    
    st.subheader("📊 Campaign Results")
    st.write("🌟 Selected Influencers:", influencers)
    st.write("📢 Final Awareness:", awareness[-1])
    st.write("🛒 Final Adoption:", adoption[-1])
    
    # Line Chart
    fig, ax = plt.subplots()
    ax.plot(awareness, label="Awareness")
    ax.plot(adoption, label="Adoption")
    ax.set_xlabel("Time Steps")
    ax.set_ylabel("Users")
    ax.set_title("Campaign Growth")
    ax.legend()
    st.pyplot(fig)
    
    # Network Visualization
    st.subheader("🌐 Network Visualization")
    pos = nx.spring_layout(G)
    
    colors = []
    for node in G.nodes():
        if node in influencers:
            colors.append("red")     # Influencers
        elif state[node] == 2:
            colors.append("green")   # Adopted
        elif state[node] == 1:
            colors.append("yellow")  # Aware
        else:
            colors.append("blue")    # Unaware
    
    plt.figure(figsize=(8,6))
    nx.draw(G, pos, node_color=colors, with_labels=False)
    st.pyplot(plt)