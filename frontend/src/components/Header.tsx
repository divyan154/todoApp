import { Heading, Flex, Box, Container } from "@chakra-ui/react";
import { FiCheckSquare } from "react-icons/fi";

const Header = () => {
  return (
    <Box
      as="nav"
      bg="blue.600"
      color="white"
      width="100%"
      position="fixed"
      top="0"
      left="0"
      right="0"
      zIndex="1000"
      boxShadow="md"
    >
      <Container maxW="container.xl">
        <Flex align="center" padding="1.25rem" gap={3}>
          <FiCheckSquare size={28} />
          <Heading as="h1" size="xl" fontWeight="bold">
            TodoApp
          </Heading>
        </Flex>
      </Container>
    </Box>
  );
};

export default Header;
