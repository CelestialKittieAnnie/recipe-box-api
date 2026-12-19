from app import create_app

app1 = create_app()
app2 = create_app()

print("app1 id:", id(app1))
print("app2 id:", id(app2))
print("same object?", app1 is app2)
