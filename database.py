from pymongo import MongoClient
import certifi

uri="mongodb+srv://raghavi_admin:Raghavi123@attendance-cluster.tvwc1ai.mongodb.net/?retryWrites=true&w=majority&appName=attendance-cluster"

client=MongoClient(
    uri,
    tls=True,
    tlsCAFile=certifi.where()
)

db=client["attendanceDB"]

workers=db["workers"]
attendance = db["attendance"]