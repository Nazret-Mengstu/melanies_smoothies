# Importerar bibliotek som behövs
import streamlit as st
from snowflake.snowpark.functions import col
import requests

# Visar appens titel med emojis
st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

# Visar en beskrivning under titeln
st.write("Choose the fruits you want in your custom smoothie!")

name_on_order = st.text_input('Name om Smoothie: ')
st.write('The name on your smoothie will be', name_on_order)

# Skapar en anslutning till Snowflake
cnx = st.connection("snowflake")
session = cnx.session()

# ÄNDRING 1: Hämtar både FRUIT_NAME och SEARCH_ON från tabellen
my_dataframe = session.table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS").select(
    col("FRUIT_NAME"),
    col("SEARCH_ON")
)

# Visar tabellen med frukter (avkommentera om du vill se den)
# st.dataframe(data=my_dataframe, use_container_width=True)

# ÄNDRING 2: Hämtar endast fruktnamnen som ska visas i listan
fruit_names = [
    row["FRUIT_NAME"]
    for row in my_dataframe.select("FRUIT_NAME").collect()
]

# Skapar en multiselect där användaren kan välja ingredienser
ingredients_list = st.multiselect(
    'Choose up to 5 ingredients:',
    fruit_names,
    max_selections=5
)

# Fortsätter endast om minst en ingrediens har valts
if ingredients_list:

    # Skapar en tom textsträng
    ingredients_string = ''

    # Går igenom de valda ingredienserna
    for fruit_chosen in ingredients_list:

        # Lägger till varje frukt i ingredienslistan
        ingredients_string += fruit_chosen + ' '

        # ÄNDRING 3: Hämtar rätt SEARCH_ON för den valda frukten
        search_on = my_dataframe.filter(
            col("FRUIT_NAME") == fruit_chosen
        ).select("SEARCH_ON").collect()[0]["SEARCH_ON"]

        # ÄNDRING 4: Använder SEARCH_ON istället för FRUIT_NAME i API-anropet
        smoothiefroot_response = requests.get(
            "https://my.smoothiefroot.com/api/fruit/" + search_on
        )

        # Visar rubriken för den valda frukten
        st.subheader(fruit_chosen + ' Nutrition Information')

        # Omvandlar API-svaret från JSON och visar det som en tabell
        sf_df = st.dataframe(
            data=smoothiefroot_response.json(),
            use_container_width=True
        )

    # Visar ingredienserna vid felsökning (valfritt)
    # st.write(ingredients_string)

    # Skapar en SQL-fråga som sparar både ingredienser och kundens namn
    my_insert_stmt = """
        INSERT INTO SMOOTHIES.PUBLIC.ORDERS (INGREDIENTS, NAME_ON_ORDER)
        VALUES ('""" + ingredients_string + """', '""" + name_on_order + """')
    """

    # Visar SQL-frågan så att vi kan kontrollera den
    st.write(my_insert_stmt)

    # st.stop() är bortkommenterad så att appen kan fortsätta
    # st.stop()

    # Skapar en knapp för beställningen
    time_to_insert = st.button('Submit Order')

    # Kontrollerar om användaren klickade på knappen
    if time_to_insert:

        # Sparar beställningen i Snowflake
        session.sql(my_insert_stmt).collect()

        # Visar ett bekräftelsemeddelande
        st.success('Your Smoothie is ordered!', icon='✅')
