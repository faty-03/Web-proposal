from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Run the app on port 5001
