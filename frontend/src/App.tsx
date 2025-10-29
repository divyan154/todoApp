import { ChakraProvider, Box } from "@chakra-ui/react";
import { defaultSystem } from "@chakra-ui/react";
import Header from "./components/Header";
import Todos from "./components/Todos";

function App() {
  return (
    <ChakraProvider value={defaultSystem}>
      <Box minH="100vh" bg="gray.50">
        <Header />
        <Todos />
      </Box>
    </ChakraProvider>
  );
}

export default App;
