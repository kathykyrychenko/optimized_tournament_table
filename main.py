from cli import get_args


def main():
    args = get_args()
    print("Файл з матчами:", args.file)
    print("Коефіцієнт згасання:", args.damping)
    print("Максимум ітерацій:", args.max_iter)
    print("Точність:", args.tol)
    print("Показати команд:", args.top)
    print("Вихідний файл:", args.output)


if __name__ == "__main__":
    main()
