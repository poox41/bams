package com.example.demo.util;

import org.junit.jupiter.api.Test;

public class TestClusterUtil {

    @Test
    public void testGetNamespaceUUID(){
        String uuid = ClusterUtil.getNamespaceUUID();
        System.out.println(uuid);
    }

      @Test
    public void testGetClusterCode(){
        String uuid = ClusterUtil.getClusterCode();
        System.out.println(uuid);
    }

}
