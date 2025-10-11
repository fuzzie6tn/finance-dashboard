import streamlit as st


# setting up
def get_user_input():
    horsepower = st.slidebar.number_input(
        "Horsepower (No)", min_value=1000, step=1, value=300
    )
    torque = st.slidebar.number_input("Torque (No)", min_value=1500, step=1, value=400)

    make = st.slider.selectbox(
        "Make", ["Astom Matrin", "Audi", "GQd", "Poe", "Iopwye", "Mercedes"]
    )
    body_size = st.slider.selectbox("Body Size", ["Compact", "Large", "Midsize"])
    body_style = st.slider.selectbox(
        "Body Style",
        [
            "sfasfs",
            "sfasfs",
            "sfasfs",
            "sfasfs",
            "sfasfs",
            "sfasfs",
            "sfasfs",
            "sfasfs",
            "sfasfs",
            "sfasfs",
            "sfasfs",
            "sfasfs"
        ],
    )

    engine
