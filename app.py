import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import requests

FILE_ID_JAL = '1BbR3kTMhAQmirwYa2NkMVlGV4TaGpNlf'
FILE_ID_PP = '16EBrcFZTNjm82JwiZTY3Bl8m8Abs1O4h'
FILE_ID_SP = '18i89e4m9KKROd-y8EEqGSQjO-5eB_R84'
FILE_ID_ABOUT = '1jkqSB4Xy7pG-AqiAQ-cv7rIEanQUCT9x' #md
url_jal = f'https://drive.google.com/uc?export=download&id={FILE_ID_JAL}'
url_pp = f'https://drive.google.com/uc?export=download&id={FILE_ID_PP}'
url_sp = f'https://drive.google.com/uc?export=download&id={FILE_ID_SP}'
markdown_file_path = f'https://drive.google.com/uc?export=download&id={FILE_ID_ABOUT}'

latitude = 20.67622683590842
longitude = -103.34613656040588

delitos = ('Robo a bancos', 'Robo a carga pesada', 'Robo casa habitación', 'Robo a cuentahabientes',
            'Robo a interior de vehículos', 'Robo a negocio', 'Robo a persona', 'Robo a vehículos particulares', 
            'Robo de autopartes', 'Robo de motocicleta', 'Violencia familiar', 'Abuso sexual infantil',   
            'Violación', 'Feminicidio', 'Homicidio doloso','Lesiones dolosas')

column_config = {
    'dependencia': 'Dependencia',
    'direccion': 'Dirección',
    'telefono': 'Teléfono'
}

@st.cache_data(show_spinner = 'Cargando datos...')
def load_data():
    df_jalisco = pd.read_csv(url_jal)
    df_purpura = pd.read_csv(url_pp)
    df_seguridad = pd.read_csv(url_sp)
    return df_jalisco, df_purpura, df_seguridad

df_jal, df_pp, df_sp = load_data()

def main():
    st.title('GeoDelito') #h1
    st.header('Incidencia delictiva de Jalisco') #h2
    
    st.set_page_config(
    page_title = 'GeoDelito',
    page_icon = '🌐',
    layout = 'wide',
    initial_sidebar_state = 'expanded'
    )

    mapa, contacto, enlaces, acerca = st.tabs(['Mapa', 'Contactos', 'Enlaces', 'Acerca de'])

    with mapa:  

        with st.form('Delitos fuero común'):  
       
            age = st.slider("Selecciona un año", 2017, 2025, value = 2025)
            selection = st.pills('Selecciona un delito', delitos, selection_mode = 'single')
            st.form_submit_button('Actualizar')
        
        fig = go.Figure()

        if selection:
            df_jal_s = df_jal[(df_jal['delito'] == selection) & (df_jal['Año'] == age)]
    
            fig.add_trace(go.Scattermap(
                lat = df_jal_s['y'],
                lon = df_jal_s['x'],
                mode = 'markers',
                customdata = df_jal_s[['delito', 'fecha', 'hora']],
                hovertemplate =
                    '<b>🚨 </b> %{customdata[0]}<br>' +
                    '<b>📅 </b> %{customdata[1]}<br>' +
                    '<b>⏰ </b> %{customdata[2]}<br>' +
                    '<extra></extra>',
                marker = dict(size = 16, color = df_jal_s['color']),
                )
            )

        fig.add_trace(go.Scattermap(
            lat = df_pp['y'],
            lon = df_pp['x'],
            mode = 'markers',
            customdata = df_pp[['tipo', 'nombre']],
            hovertemplate =
                '<b>🏷️ </b> %{customdata[0]}<br>' +
                '<b>📍 </b> %{customdata[1]}<br>' +
                '<extra></extra>',
            marker = dict(size = 16, color = '#8D4199'),
            )
        )

        fig.add_trace(go.Scattermap(
            lat = df_sp['y'],
            lon = df_sp['x'],
            mode = 'markers',
            customdata = df_sp[['dependencia', 'direccion', 'telefono']],
            hovertemplate =
                '<b>👮 </b> %{customdata[0]}<br>' +
                '<b>📍 </b> %{customdata[1]}<br>' +
                '<b>📞 </b> %{customdata[2]}<br>' +
                '<extra></extra>',
            marker = dict(size = 16, color = '#000080'),
            )
        )
        
        fig.update_layout(showlegend = False)
        
        fig.update_layout(
            map = dict(
                style = 'open-street-map',
                center = dict(lat = latitude, lon = longitude),  # 👈 tu centro
                zoom = 10                                # 👈 tu zoom
            ),
            height = 600,
            margin = dict(r = 0, t = 0, l = 0, b = 0)
        )
        
        st.plotly_chart(fig, use_container_width = True)
        if selection:
            st.write(len(df_jal_s), 'delitos de', selection, ' en ',age)
    
    with contacto:
        st.subheader('Contactos de Seguridad Pública')
        st.dataframe(df_sp[['dependencia', 'direccion', 'telefono']], column_config=column_config)

    with enlaces:
        st.subheader('Enlaces de interés')
        st.link_button('Agencias y delegacions de la FGE','https://fge.jalisco.gob.mx/servicios-y-programas/agencias-del-ministerio-publico/agencias-y-delegaciones')
        st.link_button('Escudo Jalisco C5','https://c5jalisco.gob.mx/')
        st.link_button('Hospitales, centros de salud y módulos de atención', 'https://ssj.jalisco.gob.mx/profesionales-de-la-salud/hospitales-a-tu-alcance')
        st.link_button('Secretaría de Igualdad Sustantiva entre Mujeres y Hombres', 'https://igualdad.jalisco.gob.mx/')
        st.link_button('Alerta de Violencia de Género contra las Mujeres', 'https://avgm.jalisco.gob.mx/')
        #st.link_button('Instituto de Información Estadística y Geográfica', 'https://iieg.gob.mx/')
    
    with acerca:

        try:
            # Muestra el contenido Markdown
            markdown_content = requests.get(markdown_file_path).text
            st.markdown(markdown_content, unsafe_allow_html=True)

        except FileNotFoundError:
            st.error(f'El archivo {markdown_file_path} no fue encontrado.')
        except Exception as e:
            st.error(f'Ocurrió un error al leer el archivo: {e}')

if __name__ == '__main__':
    main()