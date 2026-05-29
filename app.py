from flask import Flask, render_template
from flask_socketio import SocketIO
from kafka import KafkaConsumer
import json
import threading
from graph_optimizer import CityGraph

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

city_graph = CityGraph()

def kafka_listener():
    consumer = KafkaConsumer(
        'traffic-updates', 'hospital-updates',
        bootstrap_servers=['localhost:9092'],
        value_deserializer=lambda m: json.loads(m.decode('utf-8'))
    )
    
    # Give initial state immediately when thread starts
    emit_graph_state()
    
    for message in consumer:
        topic = message.topic
        data = message.value
        
        if topic == 'traffic-updates':
            u, v = data['edge']
            weight = data['weight']
            city_graph.update_traffic(u, v, weight)
        elif topic == 'hospital-updates':
            hospital = data['hospital']
            load = data['load']
            city_graph.update_hospital_load(hospital, load)
            
        # Recompute route and broadcast
        emit_graph_state()

def emit_graph_state():
    state = city_graph.get_graph_state()
    best_route = city_graph.get_best_route()
    
    payload = {
        'graph': state,
        'best_route': best_route
    }
    socketio.emit('graph_update', payload)

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    threading.Thread(target=kafka_listener, daemon=True).start()
    socketio.run(app, port=5001, allow_unsafe_werkzeug=True)
