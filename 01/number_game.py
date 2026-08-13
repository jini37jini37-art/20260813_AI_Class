import random

# 1부터 45 사이의 임의의 숫자를 정합니다.
secret_number = random.randint(1, 45)
attempts = 0

print("1부터 45 사이의 숫자를 맞춰보세요!")
print("숫자를 입력하면 힌트를 알려드립니다.")

while True:
    try:
        guess = int(input("숫자를 입력하세요 (1~45): "))
    except ValueError:
        print("숫자만 입력해주세요.")
        continue
    except EOFError:
        print("\n게임을 종료합니다.")
        break
    except KeyboardInterrupt:
        print("\n게임을 종료합니다.")
        break

    attempts += 1

    if guess < 1 or guess > 45:
        print("1부터 45 사이의 숫자를 입력해주세요.")
        continue

    if guess < secret_number:
        print("더 큰 숫자입니다!")
    elif guess > secret_number:
        print("더 작은 숫자입니다!")
    else:
        print(f"축하합니다! 정답은 {secret_number}입니다.")
        print(f"총 {attempts}번 만에 맞추셨습니다!")
        break
