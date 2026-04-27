from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import csv

app = FastAPI()
    

class Car(BaseModel):
    id: int
    modelo: str
    ano: int
    preco: float



def ler_texto():
    dados = []
    try:
        with open ('banco.csv', mode = 'r', encoding='utf-8' ) as arquivo:
            leitor = csv.DictReader(arquivo)
            for linha in leitor:
                linha['id'] = int(linha['id'])
                linha['ano'] = int(linha['ano'])
                linha['preco'] = float(linha['preco'])
                dados.append(linha)
    except FileNotFoundError:
        return[]    
    return dados   

def salvar_csv(carro_dic):
    campos = ['id','modelo','ano','preco']
    with open ('banco.csv', mode ='a', encoding='utf-8', newline='')as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writerow(carro_dic)


def alterar_csv(lista_carros):
    with open('banco.csv', mode='w', encoding='utf-8', newline='')as arquivo:
        campos = ['id','modelo','ano','preco']
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(lista_carros)

@app.get('/carros')
def puxar_todos():
    dados = ler_texto()
    return dados

@app.get('/carros/{carros_id}')
def carro_especifico(carros_id: int):
    dados = ler_texto()
    for linha in dados:
        if linha['id'] == carros_id:
            return linha
    else:
        return "Erro"
    
@app.post('/carro')
def adicionar_carro(carro: Car):
    carro_para_salvar = carro.model_dump()

    salvar_csv(carro_para_salvar)
    
    return {"mensagem": f"O modelo {carro.modelo} foi adicionado com sucesso!"}

@app.put('/carro/{carro_id}')
def alterar_carro(carro_id: int, carro_atualizado: Car):
    mudar = ler_texto()
    encontrado = False
    for carro in mudar:
        if carro['id'] == carro_id:
            carro['modelo'] = carro_atualizado.modelo
            carro['ano'] = carro_atualizado.ano
            carro['preco'] = carro_atualizado.preco
            encontrado = True
            break
    else:
        raise HTTPException(status_code=404, detail="ID não encontrado")
    
    if encontrado:
        alterar_csv(mudar) 
        return {"mensagem": f"ID {carro_id} atualizado!", "dados": carro_atualizado}
    else:
        raise HTTPException(status_code=404, detail="ID não encontrado")
    
@app.delete('/carro/{carro_id}')
def delete_carros(carro_id: int):
    mudar = ler_texto()
    encontrado = False
    for carro in mudar:
        if carro['id'] == carro_id:
            mudar.remove(carro)
            encontrado = True
            break
    else:
        raise HTTPException(status_code=404, detail="ID não encontrado")
    if encontrado:
        alterar_csv(mudar)
        return {"mensagem": f" Deletado!", "dados": mudar}
    else:
        raise HTTPException(status_code=404, detail="ID não encontrado")
