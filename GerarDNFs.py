import os
import xml.etree.ElementTree as ET
import PySimpleGUI as sg
from brazilfiscalreport.danfe import Danfe

def extrair_numero_nf(xml_content):
    try:
        # Parse do XML
        root = ET.fromstring(xml_content)

        # Definindo os namespaces corretamente
        namespaces = {
            '': 'http://www.portalfiscal.inf.br/nfe'  # Namespace padrão da NFe
        }

        # Buscando o número da NF com o namespace considerado
        numero_nf_element = root.find(".//NFe/infNFe/ide/nNF", namespaces)

        # Verificando se o elemento foi encontrado antes de acessar o texto
        if numero_nf_element is not None:
            return numero_nf_element.text
        else:
            print("Elemento nNF não encontrado.")
            return None
    except Exception as e:
        print(f"Erro: {e}")
        return None


# Função para buscar arquivos XML em uma pasta e suas subpastas
def buscar_xmls_em_subpastas(pasta_caminho):
    arquivos_xml = []
    for dirpath, dirnames, filenames in os.walk(pasta_caminho):  # Percorre a pasta e subpastas
        for filename in filenames:
            if filename.lower().endswith(".xml"):  # Verifica se o arquivo é XML
                arquivos_xml.append(os.path.join(dirpath, filename))  # Adiciona o caminho completo do arquivo XML
    return arquivos_xml

# Layout da janela
layout = [
    [sg.Text("Selecione a pasta contendo os arquivos XML:")],
    [sg.Input(key="-FOLDER_PATH-"), sg.FolderBrowse('Procurar')],
    [sg.Button("Carregar"), sg.Button("Cancelar")],
]

# Criação da janela
window = sg.Window("Buscar Arquivos XML", layout)

# Loop da interface
while True:
    event, values = window.read()
    if event in (sg.WINDOW_CLOSED, "Cancelar"):
        break
    if event == "Carregar":
        pasta_caminho = values["-FOLDER_PATH-"]
        if pasta_caminho:
            try:
                # Lista todos os arquivos XML na pasta e subpastas
                arquivos_xml = buscar_xmls_em_subpastas(pasta_caminho)
                if not arquivos_xml:
                    sg.popup_error("Nenhum arquivo XML encontrado na pasta ou nas subpastas selecionadas.")
                else:
                    sg.popup(f"{len(arquivos_xml)} arquivo(s) XML encontrado(s). Gerando PDFs...")

                    # Processa cada arquivo XML
                    for arquivo in arquivos_xml:
                        try:
                            with open(arquivo, "r", encoding="utf-8") as file:
                                xml_content = file.read()

                            # Extrai o número da NF
                            numero_nf = extrair_numero_nf(xml_content)
                            if not numero_nf:
                                numero_nf = os.path.splitext(os.path.basename(arquivo))[0]  # Nome padrão se não encontrar o número

                            # Define o nome do arquivo de saída
                            nome_pdf = f"NF - {numero_nf}.pdf"
                            caminho_pdf = os.path.join(pasta_caminho, nome_pdf)

                            # Gera o DANFE
                            danfe = Danfe(xml=xml_content)
                            danfe.output(caminho_pdf)
                        except Exception as e:
                            sg.popup_error(f"Erro ao processar {arquivo}: {e}")

                    sg.popup("Processamento concluído!", "Os PDFs foram gerados na mesma pasta dos arquivos XML.")
                break
            except Exception as e:
                sg.popup_error(f"Erro ao acessar a pasta: {e}")
        else:
            sg.popup_error("Nenhuma pasta selecionada.")

window.close()
