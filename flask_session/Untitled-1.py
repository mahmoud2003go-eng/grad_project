import random
rfa=int(input("""Welcome to the Coin Guessing Game!
Choose a method to toss the coin:
1. Using random.random()
2. Using random.randint()
Enter your choice (1 or 2):
"""))
if rfa==1 or rfa== 2:
    
    if rfa==1:
        
        rfa=random.random()
        if rfa >=0.5:
            rfa="HEADS"
        else:
            rfa="TAILS"
    else:
        rfa=random.randint(0,1)
        if rfa==1:
            rfa="HEADS"
        else:
            rfa="TAILS"
    
    hetl=input("Enter your Guess (Heads or Tails): ").upper()
    
    if hetl==rfa:
        print("Congratulations! You won")
        print("The computer's coin toss result was:", rfa)
    else:
        print("Sorry, you lost!")
        print("The computer's coin toss result was:", rfa)
else:
    print("Invalid choice. Please select either 1 or 2")
            
            