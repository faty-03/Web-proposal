# StockSim - Flask Stock Trading Simulator 
By: Faty Kebe (First year student at Temple majoring in cybersecurity, and this is my final project for my CIS 1051 class (2026))
Repo: https://github.com/faty-03/Web-proposal/tree/main
Demo Video: [[ didn't do the video yet,but working on it ]](https://youtu.be/6VqyJcHES5Y)
# What This Project Is
I built StockSim using Python and Flask so beginners can practice buying stocks without risking real money. You can create an account, search real stock tickers, check a 1-month price chart, and make fake trades while watching your cash balance and portfolio update.
# What I Used
- Backend: Python, Flask, Flask-login, SQLite(SQLAlchemy)
- Frontend: HTML, Bootstrap 5, Chart.js

# Challenges & What I learned
- Getting the Sell Button & Trade Form Working: At first, my Sell button on 'stock_detail.html' was stuck disabled because I didn't pass the user's current stock 'holding' properly from my Python route. Once I fixed the query in 'market.py' and handled the 'Buy' and 'Sell' form actions properly, trades updated the database cleanly.
- Template & Chart Error: Passing price history and data into Chart.js caused syntax and JSON errors until I formatted it with 'tojson' and made sure the route always sent a fallback list.
- Takeaway: Debugging 'BuildError' messages and connecting HTML forms to SQLite taught me how all the pieces of a Flask app actually talk to each other-and how important it is to test every button after making changes. 
- Using AI as A Learning Tool:  I used AI as a coding assistant to help troubleshoot bugs(like fixing route mismatches and Chart.js data formatting), explain Flask concepts, and understand why certain errors were happening so I could fix them myself. 
- Watching the CS50 Tracks 2019 - Web - Flask was also helpful. 


