import re

ruta_main = "/root/cresco-bot/src/main.py"

with open(ruta_main, "r") as f:
    code = f.read()

# 1. Inyectar la importación del nuevo núcleo inteligente
if "from smart_core import SmartCore" not in code:
    code = "from smart_core import SmartCore\n" + code

# 2. Inicializar el SmartCore dentro de la estructura del bot
if "self.smart_core = SmartCore()" not in code:
    code = re.sub(
        r"(def __init__\(self.*?\):)",
        r"\1\n        self.smart_core = SmartCore()",
        code,
        flags=re.DOTALL
    )

# 3. Interceptar la lógica de salida para obligar al bot a respetar el suelo de $1.5 a $2
if "verificar_salida_inteligente" not in code:
    code = re.sub(
        r"if (.*?precio_actual.*?>=.*?take_profit_porcentaje.*?):",
        r"es_tiempo_de_salir, motivo = self.smart_core.verificar_salida_inteligente('LONG', self.precio_entrada, precio_actual, self.cantidad_operacion)\n            if es_tiempo_de_salir:",
        code
    )
    code = re.sub(
        r"if (.*?precio_actual.*?<=.*?take_profit_porcentaje_short.*?):",
        r"es_tiempo_de_salir, motivo = self.smart_core.verificar_salida_inteligente('SHORT', self.precio_entrada, precio_actual, self.cantidad_operacion)\n            if es_tiempo_de_salir:",
        code
    )

# 4. Modificar la colocación del Stop Loss usando las murallas institucionales
if "calcular_stop_protegido" not in code:
    code = re.sub(
        r"self.stop_loss = precio_entrada \* \(1 - 0.00015\)",
        r"self.stop_loss = self.smart_core.calcular_stop_protegido('LONG', precio_entrada)",
        code
    )
    code = re.sub(
        r"self.stop_loss = precio_entrada \* \(1 \+ 0.00015\)",
        r"self.stop_loss = self.smart_core.calcular_stop_protegido('SHORT', precio_entrada)",
        code
    )

# 5. Inyectar la sanción matemática en la matriz de Markov cuando toca un STOP
if "aplicar_sancion_markov" not in code:
    code = re.sub(
        r"print\(.*?STOP.*?\)",
        r"print('❌ STOP DETECTADO: Aplicando sanción matemática a la matriz de Markov.')\n            self.matriz_transicion = self.smart_core.aplicar_sancion_markov(self.matriz_transicion, self.ultimo_patron, self.tipo_operacion)",
        code
    )

with open(ruta_main, "w") as f:
    f.write(code)

print("¡Fusión completada con éxito al 1000% en src/main.py!")
