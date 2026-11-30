
function WelcomeScreen() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center px-4 text-center">
      <h1 className="text-3xl font-semibold tracking-tight text-gray-900">
        Welcome to DevDocs AI
      </h1>

      <p className="mt-3 max-w-lg text-sm leading-6 text-gray-500">
        Ask questions about developer documentation and get clear,
        documentation-based answers.
      </p>
    </main>
  );
}

export default WelcomeScreen;
