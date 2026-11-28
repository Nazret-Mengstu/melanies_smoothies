
# Importerar bibliotek som behövs
import streamlit as st
from snowflake.snowpark.functions import col
import requests
import pandas as pd

# Visar appens titel med emojis
st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

# Visar en beskrivning under titeln
st.write("Choose the fruits you want in your custom smoothie!")

# Hämtar kundens namn
name_on_order = st.text_input('Name om Smoothie: ')
st.write('The name on your smoothie will be', name_on_order)

# Skapar en anslutning till Snowflake
cnx = st.connection("snowflake")
session = cnx.session()

# Hämtar både FRUIT_NAME och SEARCH_ON från Snowflake
my_dataframe = session.table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS").select(
    col("FRUIT_NAME"),
    col("SEARCH_ON")
)

# Visar Snowpark-tabellen vid felsökning
# st.dataframe(data=my_dataframe, use_container_width=True)
# st.stop()

# Omvandlar Snowpark DataFrame till Pandas DataFrame
# så att vi kan använda Pandas-funktionen loc
pd_df = my_dataframe.to_pandas()

# Visar Pandas-tabellen vid felsökning
# st.dataframe(pd_df)
# st.stop()

# Hämtar fruktnamnen som ska visas i Multiselect
fruit_names = pd_df["FRUIT_NAME"].tolist()

# Låter användaren välja upp till fem ingredienser
ingredients_list = st.multiselect(
    'Choose up to 5 ingredients:',
    fruit_names,
    max_selections=5
)

# Fortsätter bara om användaren har valt ingredienser
if ingredients_list:

    # Skapar en tom textsträng för beställningen
    ingredients_string = ''

    # Går igenom varje vald frukt
    for fruit_chosen in ingredients_list:

        # Lägger till frukten i ingredienslistan
        ingredients_string += fruit_chosen + ' '

        # Hämtar SEARCH_ON för den valda frukten med Pandas loc
        search_on = pd_df.loc[
            pd_df['FRUIT_NAME'] == fruit_chosen,
            'SEARCH_ON'
        ].iloc[0]

        # Visar vilket söknamn som ska användas i API:et
        st.write(
            'The search value for ',
            fruit_chosen,
            ' is ',
            search_on,
            '.'
        )

        # Visar rubriken för fruktens näringsinformation
        st.subheader(fruit_chosen + ' Nutrition Information')

        # Hämtar näringsinformationen med SEARCH_ON
        smoothiefroot_response = requests.get(
            "https://my.smoothiefroot.com/api/fruit/" + search_on
        )

        # Visar API-svaret i en tabell
        sf_df = st.dataframe(
            data=smoothiefroot_response.json(),
            use_container_width=True
        )

    # Visar ingredienslistan vid felsökning
    # st.write(ingredients_string)

    # Skapar SQL-frågan för att spara beställningen
    my_insert_stmt = """
        INSERT INTO SMOOTHIES.PUBLIC.ORDERS (INGREDIENTS, NAME_ON_ORDER)
        VALUES ('""" + ingredients_string + """', '""" + name_on_order + """')
    """

    # Visar SQL-frågan för att kontrollera den
    st.write(my_insert_stmt)

    # Stoppar appen vid felsökning (avaktiverad)
    # st.stop()

    # Skapar knappen för beställningen
    time_to_insert = st.button('Submit Order')

    # Kontrollerar om användaren klickade på knappen
    if time_to_insert:

        # Sparar beställningen i Snowflake
        session.sql(my_insert_stmt).collect()

        # Visar bekräftelsemeddelandet
        st.success('Your Smoothie is ordered!', icon='✅')
