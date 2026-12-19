from app import create_app

dev_app = create_app("development")
test_app = create_app("testing")
prod_app = create_app("production")

for name, app in [("development", dev_app), ("testing", test_app), ("production", prod_app)]:
    print(
        f"{name}: DEBUG={app.config['DEBUG']}, "
        f"TESTING={app.config['TESTING']}, "
        f"DATABASE={app.config['DATABASE']}"
    )
