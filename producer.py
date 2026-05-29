import time
import json
import random
from kafka import KafkaProducer

def get_producer():
    return KafkaProducer(
        bootstrap_servers=['localhost:9092'],
        value_serializer=lambda v: json.dumps(v).encode('utf-8')
    )

def simulate_data():
    producer = get_producer()
    
    edges = [
        ('Ambulance', 'A'), ('A', 'B'), ('A', 'C'), ('B', 'D'), 
        ('C', 'E'), ('B', 'C'), ('D', 'E'), ('D', 'H1'), 
        ('E', 'H2'), ('C', 'H2')
    ]
    hospitals = ['H1', 'H2']
    
    print("Starting Ambulance Optimization Data Simulation...")
    
    while True:
        # Simulate traffic change on a random edge
        edge = random.choice(edges)
        # Random weight between 1 (clear) to 15 (heavy traffic)
        new_weight = round(random.uniform(1.0, 15.0), 2)
        traffic_msg = {"edge": edge, "weight": new_weight}
        producer.send('traffic-updates', traffic_msg)
        print(f"Traffic Update: Edge {edge[0]}-{edge[1]} weight is now {new_weight}")
        
        # Simulate hospital load change
        if random.random() > 0.5:
            hospital = random.choice(hospitals)
            # Random load between 0 (empty) to 100 (full)
            new_load = random.randint(0, 100)
            hospital_msg = {"hospital": hospital, "load": new_load}
            producer.send('hospital-updates', hospital_msg)
            print(f"Hospital Update: {hospital} load is now {new_load}")
            
        time.sleep(random.uniform(1.0, 3.0))

if __name__ == "__main__":
    simulate_data()
