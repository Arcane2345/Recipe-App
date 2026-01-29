import streamlit as st
import requests
from concurrent.futures import ThreadPoolExecutor

st.set_page_config(page_title="Recipe Explorer", layout="wide")

st.title("🍽️ Recipe Explorer")
st.write("Fetch recipes from TheMealDB API")

BASE_URL = "https://www.themealdb.com/api/json/v1/1/search.php?f="
MAX_LIMIT = 500

@st.cache_data(show_spinner=False)
def fetch_by_letter(letter):
    try:
        res = requests.get(BASE_URL + letter, timeout=5)
        data = res.json()
        meals = data.get("meals")
        if not meals:
            return []
        return [{
            "name": m["strMeal"],
            "category": m["strCategory"],
            "area": m["strArea"],
            "instructions": m["strInstructions"],
            "image": m["strMealThumb"]
        } for m in meals]
    except:
        return []

def fetch_recipes(limit):
    recipes = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        for result in executor.map(fetch_by_letter, "abcdefghijklmnopqrstuvwxyz"):
            recipes.extend(result)
            if len(recipes) >= limit:
                break
    return recipes[:limit]

num_to_fetch = st.number_input(
    "How many recipes should be fetched?",
    min_value=1,
    max_value=MAX_LIMIT,
    value=20,
    step=5
)

search_query = st.text_input("Search recipes by name")
show_all = st.checkbox("Show all fetched recipes")

if "recipes" not in st.session_state:
    st.session_state.recipes = []

if st.button("Fetch Recipes"):
    with st.spinner("Fetching recipes..."):
        st.session_state.recipes = fetch_recipes(num_to_fetch)
    st.success(f"Fetched {len(st.session_state.recipes)} recipes!")

recipes = st.session_state.recipes

if search_query:
    recipes = [
        r for r in recipes
        if search_query.lower() in r["name"].lower()
    ]

if not show_all:
    recipes = recipes[:num_to_fetch]

for recipe in recipes:
    st.subheader(recipe["name"])
    st.image(recipe["image"], width=250)
    st.markdown(f"**Category:** {recipe['category']}")
    st.markdown(f"**Cuisine:** {recipe['area']}")
    with st.expander("Instructions"):
        st.write(recipe["instructions"])
    st.divider()
