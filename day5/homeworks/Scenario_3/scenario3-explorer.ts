// Scenario 3: The Public API Explorer
// Fetch users and posts from https://jsonplaceholder.typicode.com (in parallel, with a
// timeout), combine them, and answer three questions.
//
// Run (from day5):
//   npx tsc -p homeworks/Scenario_3
//   node homeworks/Scenario_3/dist/scenario3-explorer.js

const BASE_URL = "https://jsonplaceholder.typicode.com";
const TIMEOUT_MS = 5000; // a slow request gives up after 5 seconds
const KEYWORD = "aperiam"; // the keyword we search for in post bodies

// 1) Shapes of the data we use -----------------------------------------------------

interface User {
  id: number;
  name: string;
}

interface Post {
  userId: number;
  id: number;
  title: string;
  body: string;
}

// 2) Fetch with a timeout ----------------------------------------------------------

async function fetchJson<T>(path: string): Promise<T> {
  // AbortSignal.timeout cancels the request if it takes longer than TIMEOUT_MS
  const response = await fetch(`${BASE_URL}${path}`, { signal: AbortSignal.timeout(TIMEOUT_MS) });
  if (!response.ok) {
    throw new Error(`GET ${path} failed with HTTP ${response.status}`);
  }
  return (await response.json()) as T;
}

// 3) Questions ---------------------------------------------------------------------

function postsOfUser(user: User, posts: Post[]): Post[] {
  return posts.filter((post) => post.userId === user.id);
}

// Which user has written the most posts?
function userWithMostPosts(users: User[], posts: Post[]): { user: User; count: number } {
  let topUser = users[0];
  let topCount = 0;
  for (const user of users) {
    const count = postsOfUser(user, posts).length;
    if (count > topCount) {
      topUser = user;
      topCount = count;
    }
  }
  return { user: topUser, count: topCount };
}

// What is the average post title length per user?
function averageTitleLength(user: User, posts: Post[]): number {
  const userPosts = postsOfUser(user, posts);
  if (userPosts.length === 0) {
    return 0;
  }
  const totalLength = userPosts.reduce((sum, post) => sum + post.title.length, 0);
  return totalLength / userPosts.length;
}

// Which users have posts whose body includes the keyword?
function usersWithKeyword(users: User[], posts: Post[], keyword: string): User[] {
  return users.filter((user) =>
    postsOfUser(user, posts).some((post) => post.body.toLowerCase().includes(keyword.toLowerCase()))
  );
}

// 4) Main --------------------------------------------------------------------------

async function main(): Promise<void> {
  try {
    // both requests start at the same time; Promise.all waits for both
    const [users, posts] = await Promise.all([
      fetchJson<User[]>("/users"),
      fetchJson<Post[]>("/posts"),
    ]);
    console.log(`Fetched ${users.length} users and ${posts.length} posts.\n`);

    const top = userWithMostPosts(users, posts);
    console.log("1) User with the most posts:");
    console.log(`   ${top.user.name} (${top.count} posts)\n`);

    console.log("2) Average post title length per user:");
    for (const user of users) {
      console.log(`   ${user.name}: ${averageTitleLength(user, posts).toFixed(1)} characters`);
    }

    const matches = usersWithKeyword(users, posts, KEYWORD);
    console.log(`\n3) Users with a post whose body includes "${KEYWORD}" (${matches.length}):`);
    for (const user of matches) {
      console.log(`   ${user.name}`);
    }
  } catch (error) {
    if (error instanceof Error && error.name === "TimeoutError") {
      console.error(`Request timed out after ${TIMEOUT_MS / 1000} seconds.`);
    } else {
      const message = error instanceof Error ? error.message : String(error);
      console.error(`Request failed: ${message}`);
    }
    process.exitCode = 1;
  }
}

main();
