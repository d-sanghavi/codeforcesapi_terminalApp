import requests
import datetime
try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
API_BASE_URL = "https://codeforces.com/api/"
def get_user_info():
    """Fetches and displays information for a Codeforces user."""
    handle = input("Enter the Codeforces handle: ")
    if not handle:
        print("Handle cannot be empty.")
        return
    try:
        user_info_url = f"{API_BASE_URL}user.info?handles={handle}"
        response = requests.get(user_info_url)
        response.raise_for_status() 
        data = response.json()
        if data['status'] != 'OK':
            print(f"Error: {data.get('comment', 'Unknown error')}")
            return
        user = data['result'][0]
        rating = user.get('rating', 'Unrated')
        rank = user.get('rank', 'Unranked')
        max_rating = user.get('maxRating', 'N/A')
        max_rank = user.get('maxRank', 'N/A')
        print("\n--- User Information ---")
        print(f"Handle: {user.get('handle')}")
        print(f"Rating: {rating} ({rank})")
        print(f"Max Rating: {max_rating} ({max_rank})")
        print(f"Contribution: {user.get('contribution')}")
        print(f"Registered: {datetime.datetime.fromtimestamp(user.get('registrationTimeSeconds')).strftime('%Y-%m-%d')}")
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        if response.status_code == 404:
            print(f"User with handle '{handle}' not found.")
        return
    except requests.exceptions.RequestException as req_err:
        print(f"An error occurred: {req_err}")
        return
    except (KeyError, IndexError):
        print(f"Could not parse user data. User '{handle}' may not exist.")
        return
    try:
        user_status_url = f"{API_BASE_URL}user.status?handle={handle}"
        response = requests.get(user_status_url)
        response.raise_for_status()
        data = response.json()
        if data['status'] != 'OK':
            print(f"Could not fetch submission stats: {data.get('comment', 'Unknown error')}")
            return
        submissions = data['result']
        solved_problems = set()
        for sub in submissions:
            if sub['verdict'] == 'OK':
                problem_id = f"{sub['problem']['contestId']}-{sub['problem']['index']}"
                solved_problems.add(problem_id)

        print(f"Total Problems Solved: {len(solved_problems)}")
        print("------------------------\n")
    except requests.exceptions.RequestException as req_err:
        print(f"An error occurred while fetching submission stats: {req_err}")
    except KeyError:
        print("Could not parse submission data.")
def compare_users():
    handle1 = input("Enter the first Codeforces handle: ").strip()
    handle2 = input("Enter the second Codeforces handle: ").strip()
    if not handle1 or not handle2:
        print("Handles cannot be empty.")
        return
    try:
        url = f"{API_BASE_URL}user.info?handles={handle1};{handle2}"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        if data['status'] != 'OK':
            print(f"Error: {data.get('comment', 'Unknown error')}")
            return
        users = {user['handle'].lower(): user for user in data['result']}
        user1 = users.get(handle1.lower())
        user2 = users.get(handle2.lower())
        if not user1:
            print(f"User '{handle1}' not found.")
        if not user2:
            print(f"User '{handle2}' not found.")
        if not user1 or not user2:
            return
        print("\n--- User Comparison ---")
        print(f"{'Metric':<15} | {'Handle: ' + user1.get('handle'):<25} | {'Handle: ' + user2.get('handle'):<25}")
        print("-" * 70)
        rating1 = user1.get('rating', 'Unrated')
        rating2 = user2.get('rating', 'Unrated')
        print(f"{'Rating':<15} | {str(rating1):<25} | {str(rating2):<25}")
        rank1 = user1.get('rank', 'Unranked')
        rank2 = user2.get('rank', 'Unranked')
        print(f"{'Rank':<15} | {str(rank1):<25} | {str(rank2):<25}")
        max_rating1 = user1.get('maxRating', 'N/A')
        max_rating2 = user2.get('maxRating', 'N/A')
        print(f"{'Max Rating':<15} | {str(max_rating1):<25} | {str(max_rating2):<25}")
        max_rank1 = user1.get('maxRank', 'N/A')
        max_rank2 = user2.get('maxRank', 'N/A')
        print(f"{'Max Rank':<15} | {str(max_rank1):<25} | {str(max_rank2):<25}")
        print("-----------------------\n")
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
    except requests.exceptions.RequestException as req_err:
        print(f"An error occurred: {req_err}")
    except (KeyError, IndexError):
        print("Could not parse user data.")
def show_rating_chart():
    """Fetches a user's rating history and displays it in a chart."""
    if not MATPLOTLIB_AVAILABLE:
        print("\nError: The 'matplotlib' library is required for this feature.")
        print("Please install it by running: pip install matplotlib\n")
        return
    handle = input("Enter the Codeforces handle: ").strip()
    if not handle:
        print("Handle cannot be empty.")
        return
    try:
        url = f"{API_BASE_URL}user.rating?handle={handle}"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        if data['status'] != 'OK':
            print(f"Error: {data.get('comment', 'Could not fetch rating history.')}")
            return
        rating_changes = data['result']
        if not rating_changes:
            print(f"No rating history found for user '{handle}'.")
            return
        ratings = [change['newRating'] for change in rating_changes]
        times = [datetime.datetime.fromtimestamp(change['ratingUpdateTimeSeconds']) for change in rating_changes]
        plt.figure(figsize=(12, 7))
        plt.plot(times, ratings, marker='o', linestyle='-', color='b')
        plt.title(f"Rating History for {handle}")
        plt.xlabel("Date")
        plt.ylabel("Rating")
        plt.grid(True)
        plt.xticks(rotation=45)
        plt.tight_layout() 
        max_rating = max(ratings)
        min_rating = min(ratings)
        max_idx = ratings.index(max_rating)
        min_idx = ratings.index(min_rating)
        plt.annotate(f'Max: {max_rating}', xy=(times[max_idx], max_rating), xytext=(times[max_idx], max_rating + 15))
        plt.annotate(f'Min: {min_rating}', xy=(times[min_idx], min_rating), xytext=(times[min_idx], min_rating - 25))
        print("\nDisplaying rating chart... Close the chart window to continue.")
        plt.show()
        print("\n")
    except requests.exceptions.RequestException as req_err:
        print(f"An error occurred: {req_err}")
    except (KeyError, IndexError):
        print(f"Could not parse rating data for user '{handle}'.")
def get_contest_info():
    try:
        contest_list_url = f"{API_BASE_URL}contest.list"
        response = requests.get(contest_list_url)
        response.raise_for_status()
        data = response.json()
        if data['status'] != 'OK':
            print(f"Error: {data.get('comment', 'Unknown error')}")
            return
        contests = data['result']
        upcoming_contests = [c for c in contests if c['phase'] == 'BEFORE']
        past_contests = [c for c in contests if c['phase'] == 'FINISHED']
        choice = input("View (1) Upcoming or (2) Past contests? ")
        if choice == '1':
            print("\n--- Upcoming Contests ---")
            if not upcoming_contests:
                print("No upcoming contests found.")
            else:
                for contest in reversed(upcoming_contests[:10]):
                    start_time = datetime.datetime.fromtimestamp(contest['startTimeSeconds'])
                    duration = datetime.timedelta(seconds=contest['durationSeconds'])
                    print(f"\nName: {contest['name']}")
                    print(f"  Start: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
                    print(f"  Duration: {duration}")
        elif choice == '2':
            print("\n--- Past 10 Contests ---")
            for contest in sorted(past_contests, key=lambda x: x['startTimeSeconds'], reverse=True)[:10]:
                start_time = datetime.datetime.fromtimestamp(contest['startTimeSeconds'])
                print(f"\nName: {contest['name']}")
                print(f"  Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            print("Invalid choice.")
        print("------------------------\n")
    except requests.exceptions.RequestException as req_err:
        print(f"An error occurred: {req_err}")
    except KeyError:
        print("Could not parse contest data.")
def get_problem_explorer():
    tags_input = input("Enter problem tags, comma-separated (e.g., dp,graphs): ").strip()
    min_diff_str = input("Enter minimum difficulty (optional, e.g., 1200): ").strip()
    max_diff_str = input("Enter maximum difficulty (optional, e.g., 1600): ").strip()
    if not tags_input:
        print("Tags cannot be empty.")
        return
    tags = ';'.join(tag.strip() for tag in tags_input.split(','))
    try:
        min_diff = int(min_diff_str) if min_diff_str else 0
        max_diff = int(max_diff_str) if max_diff_str else float('inf')
    except ValueError:
        print("Invalid difficulty. Please enter a number.")
        return
    try:
        problemset_url = f"{API_BASE_URL}problemset.problems?tags={tags}"
        response = requests.get(problemset_url)
        response.raise_for_status()
        data = response.json()
        if data['status'] != 'OK':
            print(f"Error: {data.get('comment', 'Could not fetch problems for the specified tags.')}")
            return
        problems = data['result']['problems']
        filtered_problems = []
        for p in problems:
            rating = p.get('rating')
            if rating is not None and min_diff <= rating <= max_diff:
                filtered_problems.append(p)
        sorted_problems = sorted(filtered_problems, key=lambda x: x['rating'])
        if not sorted_problems:
            print("\nNo problems found matching your criteria.")
            return
        print(f"\n--- Problems matching tags '{tags_input}' and difficulty {min_diff}-{max_diff} ---")
        for problem in sorted_problems[:20]:
            print(f"\nName: {problem['name']} ({problem['contestId']}{problem['index']})")
            print(f"  Difficulty: {problem.get('rating', 'N/A')}")
            print(f"  Tags: {', '.join(problem['tags'])}")
        print("-------------------------------------------------------------------\n")
    except requests.exceptions.RequestException as req_err:
        print(f"An error occurred: {req_err}")
    except KeyError:
        print("Could not parse problem data. The tags might be invalid.")
def main():
    """Main function to run the Codeforces Tool terminal app."""
    print("Welcome to the Codeforces API Tool!")
    while True:
        print("Please choose an option:")
        print("1. User Info Lookup")
        print("2. Compare Two Users")
        print("3. Show User Rating Chart")
        print("4. Contest Info")
        print("5. Problem Explorer (with filters)")
        print("6. Exit")
        choice = input("> ")
        if choice == '1':
            get_user_info()
        elif choice == '2':
            compare_users()
        elif choice == '3':
            show_rating_chart()
        elif choice == '4':
            get_contest_info()
        elif choice == '5':
            get_problem_explorer()
        elif choice == '6':
            print("Goodbye!")
            break
        else:
            print("Invalid choice, please try again.\n")
if __name__ == "__main__":
    main()

