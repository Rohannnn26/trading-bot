from flattrade import buy, sell

# Buy 10 shares of Infosys
resp = buy("INFY", 10)
print("BUY  response:", resp)

# Sell 5 shares of Reliance
resp = sell("RELIANCE", 5)
print("SELL response:", resp)
