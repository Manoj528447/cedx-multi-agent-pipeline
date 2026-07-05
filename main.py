from database.init_db import init_database
from pipeline.runner import PipelineRunner


def main():

    init_database()

    runner = PipelineRunner()

    runner.run()


if __name__ == "__main__":
    main()