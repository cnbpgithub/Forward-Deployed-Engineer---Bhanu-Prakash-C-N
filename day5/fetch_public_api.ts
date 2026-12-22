
interface Post {
    userId: number;
    id: number;
    title: string;
    body: string;
}

// async - function to run async code in a synchronous way
// await - keyword to wait for the promise to resolve or reject
// promise - an object that represents the eventual completion (or failure) of an asynchronous operation

async function getPost(){
    const response = await fetch('https://jsonplaceholder.typicode.com/posts/1');
    console.log(response);
    console.log(response.status);
    console.log(response.headers.get('Content-Type'));
    const data: Post = await response.json();
    console.log(data);
}

getInvoices();

async function getInvoices(){
    const response = await fetch('http://localhost:8000/invoices');
    console.log(response.ok);
    console.log(await response.json());

}

getPost();