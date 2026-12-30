# Import python packages
import streamlit as st
from snowflake.snowpark.functions import col
from cryptography.hazmat.primitives import serialization
import requests
import pandas as pd

# Write directly to the app
st.title(f":cup_with_straw: Customize Your Smoothie! :cup_with_straw: ")
st.write(
  """Choose the fruits you want in your custom Smoothie!.
  """
)

name_on_order = st.text_input("Name on smoothie:")
st.write("The name on your Smoothie will be:", name_on_order)

# Loads private key from Streamlit Cloud
key = serialization.load_pem_private_key(
    st.secrets["snowflake_key"]["pem"].encode(),
    password=None,
)
der = key.private_bytes(
    encoding=serialization.Encoding.DER,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
)

cnx = st.connection("snowflake", private_key=der)
session = cnx.session()
## ONLY BRING ONE COLUMN
my_dataframe = session.table("smoothies.public.fruit_options").select(col('FRUIT_NAME'), col('SEARCH_ON'))
#st.dataframe(data=my_dataframe, use_container_width=True)
#st.stop()

pd_df=my_dataframe.to_pandas()
#st.dataframe(pd_df)
#st.stop()

ingredients_list = st.multiselect(
   "Choose up to 5 ingredients:",my_dataframe,
    max_selections=5
)

if ingredients_list:
    
    ingredients_string=''
    for chosen_fruit in ingredients_list:
        ingredients_string+=chosen_fruit + ' '
        search_on=pd_df.loc[pd_df['FRUIT_NAME'] == fruit_chosen, 'SEARCH_ON'].iloc[0]
        st.write('The search value for ', fruit_chosen,' is ', search_on, '.')
        st.subheader(chosen_fruit+'Nutrition Information')
        smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/"+ chosen_fruit)
        sf_df=st.dataframe(data=smoothiefroot_response.json(), use_container_width=True)
        
    st.write(ingredients_string)

    my_insert_stmt = """ insert into smoothies.public.orders(ingredients,name_on_order)
                    values ('""" + ingredients_string + """','"""+ name_on_order + """')"""

    st.write(my_insert_stmt)
    
    time_to_insert = st.button(label="Submit order")


    #st.write(my_insert_stmt)
    if time_to_insert:
        session.sql(my_insert_stmt).collect()
        st.success('Your Smoothie is ordered, '+name_on_order+'!', icon="✅")


