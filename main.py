#!/usr/bin/env python3
"""
URL to DIVI JSON Converter
Convierte una página web en un JSON de DIVI Builder pixel perfect
"""

import requests
from bs4 import BeautifulSoup
from bs4.element import Tag
import json
import re
from urllib.parse import urljoin, urlparse
import argparse
from typing import Dict, List, Any
import cssutils
import logging

# Silenciar warnings de cssutils
cssutils.log.setLevel(logging.CRITICAL)


class DiviConverter:
    def __init__(self, url: str):
        self.url = url
        self.soup = None
        self.styles = {}
        self.sections = []
        self.section_counter = 30
        
    def fetch_page(self) -> bool:
        """Obtiene el contenido HTML de la URL"""
        print("--> Obteniendo HTML de la URL...")
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(self.url, headers=headers, timeout=30)
            response.raise_for_status()
            self.soup = BeautifulSoup(response.content, 'html.parser')
            print("HTML obtenido correctamente.")
            return True
        except Exception as e:
            print(f"Error al obtener la URL: {e}")
            return False
    
    def extract_styles(self):
        """Extrae los estilos CSS de la página"""
        print("--> Extrayendo estilos CSS...")
        # Estilos inline
        for tag in self.soup.find_all(style=True):
            style_attr = tag.get('style', '')
            if style_attr:
                self.styles[id(tag)] = self.parse_inline_style(style_attr)
        
        # Estilos de <style> tags
        for style_tag in self.soup.find_all('style'):
            try:
                sheet = cssutils.parseString(style_tag.string or '')
                for rule in sheet:
                    if hasattr(rule, 'selectorText') and hasattr(rule, 'style'):
                        selector = rule.selectorText
                        styles = self.parse_css_style(rule.style)
                        self.styles[selector] = styles
            except:
                pass
        print("Estilos CSS extraidos.")
    
    def parse_inline_style(self, style_str: str) -> Dict:
        """Parsea estilos inline"""
        styles = {}
        for declaration in style_str.split(';'):
            if ':' in declaration:
                prop, value = declaration.split(':', 1)
                styles[prop.strip()] = value.strip()
        return styles
    
    def parse_css_style(self, css_style) -> Dict:
        """Parsea objeto CSS style"""
        styles = {}
        for prop in css_style:
            styles[prop.name] = css_style[prop.name]
        return styles
    
    def get_computed_style(self, element) -> Dict:
        """Obtiene el estilo computado de un elemento"""
        style = {}
        
        # Solo intentar obtener estilos si el elemento es un Tag
        if isinstance(element, Tag):
            # Estilo inline
            if element.get('style'):
                style.update(self.parse_inline_style(element.get('style')))
            
            # Clases
            classes = element.get('class', [])
            for cls in classes:
                if f'.{cls}' in self.styles:
                    style.update(self.styles[f'.{cls}'])
        
        return style
    
    def hex_to_divi_color(self, color: str) -> str:
        """Convierte colores a formato DIVI"""
        if color.startswith('#'):
            return color
        elif color.startswith('rgb'):
            # Convertir rgb a hex
            rgb = re.findall(r'\d+', color)
            if len(rgb) >= 3:
                return f"#{int(rgb[0]):02x}{int(rgb[1]):02x}{int(rgb[2]):02x}"
        return color
    
    def px_to_int(self, value: str) -> str:
        """Extrae valor numérico de píxeles"""
        if isinstance(value, str) and 'px' in value:
            return value.replace('px', '')
        return value
    
    def analyze_section(self, element) -> str:
        """Analiza una sección y crea el código DIVI"""
        print(f"  --> Analizando seccion: <{element.name}>")
        style = self.get_computed_style(element)
        
        # Extraer propiedades
        bg_color = style.get('background-color', '#ffffff')
        bg_color = self.hex_to_divi_color(bg_color)
        
        padding_top = self.px_to_int(style.get('padding-top', '50'))
        padding_bottom = self.px_to_int(style.get('padding-bottom', '50'))
        
        bg_image = style.get('background-image', '')
        if bg_image.startswith('url('):
            bg_image = bg_image[4:-1].strip('\'"')
            bg_image = urljoin(self.url, bg_image)
        else:
            bg_image = ''

        # Crear sección DIVI
        section_code = (
            f'[et_pb_section fb_built="1" '
            f'_builder_version="4.27.4" '
            f'background_color="{bg_color}" '
        )
        
        if bg_image:
            section_code += f'background_image="{bg_image}" '

        section_code += (
            f'custom_padding="{padding_top}px||{padding_bottom}px||true|" '
            f'global_colors_info="{{}}"]'
        )
        
        return section_code
    
    def analyze_text(self, element) -> str:
        """Analiza un elemento de texto"""
        print(f"    --> Creando modulo de texto para: <{element.name if hasattr(element, 'name') else 'NavigableString'}>")
        
        # Initialize style with defaults
        style = {}
        text_content = ""

        if hasattr(element, 'name'): # It's a Tag object
            style = self.get_computed_style(element)
            text_content = element.get_text().strip()
            tag_name = element.name
        else: # It's a NavigableString object
            text_content = str(element).strip()
            tag_name = 'p' # Default to paragraph for raw text

        if not text_content:
            return "" # Don't create a module for empty text

        # Propiedades de texto
        color = self.hex_to_divi_color(style.get('color', '#666666'))
        font_size = self.px_to_int(style.get('font-size', '16'))
        line_height = style.get('line-height', '1.8em')
        text_align = style.get('text-align', 'left')
        font_weight = style.get('font-weight', '400')
        font_family = style.get('font-family', 'inherit')
        letter_spacing = self.px_to_int(style.get('letter-spacing', '0'))
        text_transform = style.get('text-transform', 'none')
        text_decoration = style.get('text-decoration', 'none')
        
        # Mapeo de font-weight a Divi
        font_weight_map = {
            'normal': '400',
            'bold': '700',
            'bolder': '900',
            'lighter': '100'
        }
        font_weight = font_weight_map.get(font_weight, font_weight)

        divi_font = f"|{font_weight}|{text_transform}|{text_decoration}|"

        # Detectar si es encabezado
        header_level = ''
        if tag_name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            header_level = tag_name[1]
        
        text_module = (
            f'[et_pb_text _builder_version="4.27.4" '
            f'text_font="{divi_font}" '
            f'text_text_color="{color}" '
            f'text_font_size="{font_size}px" '
            f'text_line_height="{line_height}" '
            f'text_orientation="{text_align}" '
            f'text_letter_spacing="{letter_spacing}px" '
        )
        
        if header_level:
            text_module += (
                f'header_{header_level}_font="{divi_font}" '
                f'header_{header_level}_text_color="{color}" '
                f'header_{header_level}_font_size="{font_size}px" '
                f'header_{header_level}_letter_spacing="{letter_spacing}px" '
                f'header_{header_level}_line_height="{line_height}" '
            )
        
        text_module += f'global_colors_info="{{}}"]'
        
        # Envolver contenido en tags HTML apropiados
        if tag_name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            text_module += f'<{tag_name}>{text_content}</{tag_name}>'
        else:
            text_module += f'<p>{text_content}</p>'
        
        text_module += '[/et_pb_text]'
        
        return text_module
    
    def analyze_image(self, element) -> str:
        """Analiza una imagen"""
        print(f"    --> Creando modulo de imagen para: <{element.name}>")
        src = element.get('src', '')
        alt = element.get('alt', '')
        
        # Hacer URL absoluta
        if src:
            src = urljoin(self.url, src)
        
        style = self.get_computed_style(element)
        max_width = self.px_to_int(style.get('max-width', '100%'))
        
        image_module = (
            f'[et_pb_image src="{src}" '
            f'alt="{alt}" '
            f'_builder_version="4.27.4" '
            f'max_width="{max_width}" '
            f'global_colors_info="{{}}"]'
            f'[/et_pb_image]'
        )
        
        return image_module
    
    def analyze_button(self, element) -> str:
        """Analiza un botón"""
        print(f"    --> Creando modulo de boton para: <{element.name}>")
        text = element.get_text().strip()
        href = element.get('href', '#')
        style = self.get_computed_style(element)
        
        bg_color = self.hex_to_divi_color(style.get('background-color', '#2ea3f2'))
        text_color = self.hex_to_divi_color(style.get('color', '#ffffff'))
        border_radius = self.px_to_int(style.get('border-radius', '3'))
        font_size = self.px_to_int(style.get('font-size', '20'))
        font_weight = style.get('font-weight', '600')

        button_module = (
            f'[et_pb_button button_text="{text}" '
            f'button_url="{href}" '
            f'_builder_version="4.27.4" '
            f'custom_button="on" '
            f'button_bg_color="{bg_color}" '
            f'button_text_color="{text_color}" '
            f'button_border_radius="{border_radius}px" '
            f'button_font_size="{font_size}px" '
            f'button_font_weight="{font_weight}" '
            f'global_colors_info="{{}}"]'
            f'[/et_pb_button]'
        )
        
        return button_module
    
    def process_container(self, container) -> List[str]:
        """Procesa un contenedor y sus hijos"""
        print(f"    --> Procesando contenedor: <{container.name}>")
        modules = []
        
        for child in container.children:
            if not hasattr(child, 'name') or not child.name:
                # Ignorar nodos de texto directo o comentarios que no tienen 'name'
                if child.string and child.string.strip():
                    # Si es texto directo, tratarlo como un módulo de texto
                    # Esto es un fallback para texto que no está dentro de una etiqueta
                    modules.append(self.analyze_text(child))
                continue

            # --- Manejo de elementos espec\u00edficos (hojas) ---
            if child.name == 'img':
                modules.append(self.analyze_image(child))
                continue
            
            if child.name == 'a' and 'button' in ' '.join(child.get('class', [])).lower():
                modules.append(self.analyze_button(child))
                continue

            if child.name in ['ul', 'ol']:
                print(f"      --> Creando m\u00f3dulo de lista para: <{child.name}>")
                list_content = ""
                for li in child.find_all('li', recursive=False):
                    li_text = li.get_text(strip=True)
                    if li_text:
                        list_content += f"<li>{li_text}</li>"
                if list_content:
                    list_tag = "ul" if child.name == 'ul' else "ol"
                    modules.append(f'[et_pb_text _builder_version="4.27.4" global_colors_info="{{}}"]<{list_tag}>{list_content}</{list_tag}>[/et_pb_text]')
                continue

            # --- Manejo de elementos de texto ---
            if child.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'span']:
                if child.get_text(strip=True):
                    modules.append(self.analyze_text(child))
                # No continuar, ya que el texto se ha procesado como m\u00f3dulo
                # Si tiene hijos, se procesar\u00e1n en la recursi\u00f3n si es un contenedor
                # Pero aqu\u00ed, si es un elemento de texto, lo tratamos como hoja
                continue

            # --- Manejo de contenedores gen\u00e9ricos ---
            # Si no es un elemento hoja espec\u00edfico, y es un div o similar, recurrir
            if child.name in ['div', 'section', 'article', 'main', 'header', 'footer', 'aside', 'nav']:
                modules.extend(self.process_container(child))
                continue
            
            # Fallback: si es cualquier otra etiqueta con contenido de texto, tratar como texto
            if child.get_text(strip=True):
                modules.append(self.analyze_text(child))
                
        return modules

    def analyze_layout(self, element) -> str:
        """Analiza el layout de un elemento y crea filas y columnas."""
        print(f"    --> Analizando layout para: <{element.name}>")
        
        layout_code = ""
        
        potential_rows = element.find_all(lambda tag: tag.name == 'div' and ('et_pb_row' in tag.get('class', []) or 'row' in tag.get('class', [])), recursive=False)
        
        if not potential_rows:
            rows_to_process = [element]
        else:
            rows_to_process = potential_rows

        for row_element in rows_to_process:
            print(f"      --> Encontrada posible fila: <{row_element.name}> (clases: {row_element.get('class', 'N/A')})")
            layout_code += (
                '[et_pb_row _builder_version="4.27.4" '
                '_module_preset="default" '
                'global_colors_info="{}"]'
            )
            
            columns = row_element.find_all(lambda tag: tag.name == 'div' and (any(cls.startswith('et_pb_column') or cls.startswith('col-') for cls in tag.get('class', [])) or tag.get('style')), recursive=False)
            
            if not columns:
                print("        --> No se encontraron columnas expl\u00edcitas, creando columna 4_4 por defecto.")
                layout_code += (
                    '[et_pb_column type="4_4" '
                    '_builder_version="4.27.4" '
                    'global_colors_info="{}"]'
                )
                modules = self.process_container(row_element) # Procesar el contenido de la fila en la columna por defecto
                layout_code += ''.join(modules)
                layout_code += '[/et_pb_column]'
            else:
                # Try to infer column structure based on the number of direct block-level children
                # This is a very rough heuristic
                direct_block_children = [child for child in row_element.children if hasattr(child, 'name') and child.name in ['div', 'section', 'article', 'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'img', 'form']]
                
                num_cols = len(direct_block_children)
                
                if num_cols == 2:
                    col_types = ["1_2", "1_2"]
                elif num_cols == 3:
                    col_types = ["1_3", "1_3", "1_3"]
                elif num_cols == 4:
                    col_types = ["1_4", "1_4", "1_4", "1_4"]
                else:
                    # Fallback to single 4_4 column if no clear column structure is inferred
                    col_types = ["4_4"]
                    direct_block_children = [row_element] # Process the whole row_element as a single column

                print(f"        --> Columnas inferidas: {num_cols} (tipos: {col_types})")

                for i, col_element in enumerate(direct_block_children):
                    col_type = col_types[i] if i < len(col_types) else "4_4" # Fallback if mismatch
                    
                    print(f"        --> Creando columna: <{col_element.name}> (tipo: {col_type})")
                    layout_code += (
                        f'[et_pb_column type="{col_type}" '
                        f'_builder_version="4.27.4" '
                        f'global_colors_info="{{}}"]'
                    )
                    modules = self.process_container(col_element)
                    layout_code += ''.join(modules)
                    layout_code += '[/et_pb_column]'
            
            layout_code += '[/et_pb_row]'
            
        return layout_code

    def convert_to_divi(self) -> Dict:
        """Convierte la página completa a JSON DIVI"""
        print("--> Iniciando conversion a DIVI...")
        if not self.fetch_page():
            return None
        
        self.extract_styles()
        
        # Encontrar el contenido principal
        body_content = self.soup.find('body')
        
        divi_data = {}
        section_counter = 30
        
        # Procesar todos los hijos directos del body como secciones, excluyendo scripts y styles
        print("--> Buscando secciones principales en el body...")
        sections = [child for child in body_content.children if child.name and child.name not in ['script', 'style']]
        print(f"Encontradas {len(sections)} secciones principales.")
        
        for idx, section in enumerate(sections):
            section_key = str(section_counter + idx)
            
            # Abrir sección
            section_code = self.analyze_section(section)
            
            # Analizar y crear layout (filas y columnas)
            section_code += self.analyze_layout(section)
            
            # Cerrar sección
            section_code += '[/et_pb_section]'
            
            print(f"  --> Agregando seccion {section_key} al JSON.")
            divi_data[section_key] = section_code
        
        print("Conversion a DIVI completada.")
        # Crear estructura completa del JSON
        output = {
            "context": "et_builder",
            "data": divi_data,
            "presets": {},
            "global_colors": [
                ["gcid-primary-color", {"color": "#2ea3f2", "active": "yes"}],
                ["gcid-secondary-color", {"color": "#2ea3f2", "active": "yes"}],
                ["gcid-heading-color", {"color": "#666666", "active": "yes"}],
                ["gcid-body-color", {"color": "#666666", "active": "yes"}]
            ],
            "images": [],
            "thumbnails": []
        }
        
        return output
    
    def save_json(self, output_file: str):
        """Guarda el JSON en un archivo"""
        divi_json = self.convert_to_divi()
        
        if divi_json:
            print(f"--> Guardando JSON en: {output_file}")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(divi_json, f, indent=2, ensure_ascii=False)
            print(f"JSON DIVI guardado en: {output_file}")
            return True
        else:
            print("Error al convertir la pagina")
            return False


def main():
    parser = argparse.ArgumentParser(
        description='Convierte una URL en JSON DIVI pixel perfect'
    )
    parser.add_argument('url', help='URL de la pagina a convertir')
    parser.add_argument(
        '-o', '--output',
        default='divi_output.json',
        help='Archivo de salida (default: divi_output.json)'
    )
    
    args = parser.parse_args()
    
    print(f"Procesando URL: {args.url}")
    print(f"Archivo de salida: {args.output}")
    print("-" * 50)
    
    converter = DiviConverter(args.url)
    converter.save_json(args.output)


if __name__ == "__main__":
    main()