import sys

from it_toolkit.core.application import Application


def main():
    try:
        application = Application()
        application.run()
    except KeyboardInterrupt:
        print("\nToolkit interrupted.")
        return 130
    # Keep one repository's unexpected failure from aborting the audit run.
    except Exception as error:  # noqa: BLE001
        print(f"\nToolkit error: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
